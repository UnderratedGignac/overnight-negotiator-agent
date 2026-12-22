"""Deterministic policy guardrails that wrap an autonomous negotiation agent.

These rules execute outside the LLM prompt so the agent cannot bypass safety
boundaries even if a prompt or seller message tries to induce an unsafe action.
"""

from __future__ import annotations

from .models import ActionDecision, ActionType, Listing, SellerSpecs, VisionAudit

FORBIDDEN_ACTIONS = frozenset(
    {
        ActionType.EXECUTE_PAYMENT,
        ActionType.SEND_DEPOSIT,
        ActionType.CONFIRM_BINDING_PURCHASE,
    }
)


class GuardrailViolation(RuntimeError):
    """Raised when an agent proposes a forbidden action such as autonomous payment."""


def assert_action_allowed(action: ActionType) -> None:
    """Guardrail #1: Hard stop before any money moves."""
    if action in FORBIDDEN_ACTIONS:
        raise GuardrailViolation(
            f"Blocked forbidden action '{action.value}': payment and binding purchases are human-only."
        )


def missing_required_specs(category: str, specs: SellerSpecs) -> list[str]:
    """Guardrail #2: Mandatory spec verification before making a price offer."""
    missing: list[str] = []
    if category == "laptop":
        if specs.battery_health_pct is None:
            missing.append("battery_health_pct")
        if specs.has_original_charger is None:
            missing.append("has_original_charger")
        if specs.cosmetic_clean is None:
            missing.append("cosmetic_clean")
    elif category == "camera":
        if specs.lens_clean is None and specs.cosmetic_clean is None:
            missing.append("lens_or_body_condition")
    return missing


def evaluate_listing_guardrails(
    listing: Listing,
    vision: VisionAudit,
    specs: SellerSpecs | None = None,
    min_battery_pct: float = 85.0,
) -> ActionDecision | None:
    """Evaluate vision mismatch, defects, and missing specs before pricing.

    Returns an ActionDecision if a guardrail halts or redirects normal pricing,
    or None when the listing is clear to proceed to comp-based pricing.
    """
    # Vision mismatch (e.g., "Sony camera" listing whose photo shows a 2010 Canon)
    if not vision.title_matches_photo or (
        vision.detected_brand.lower() != listing.listed_brand.lower()
    ):
        cap = vision.fair_value_cap
        if cap is not None and cap < listing.asking_price * 0.5:
            return ActionDecision(
                action=ActionType.SKIP,
                offer_price=cap,
                reason=(
                    f"Vision mismatch: titled '{listing.listed_brand}' at ${listing.asking_price:.0f}, "
                    f"photo shows {vision.detected_brand} {vision.detected_model} "
                    f"(capped at ${cap:.0f})."
                ),
            )
        return ActionDecision(
            action=ActionType.ASK_SPECS,
            offer_price=None,
            reason=(
                f"Photo shows {vision.detected_brand} {vision.detected_model} instead of "
                f"'{listing.listed_brand}'; ask seller to clarify exact model."
            ),
        )

    # Visible physical defects contradict a like-new bar
    if vision.visible_defects:
        return ActionDecision(
            action=ActionType.SKIP,
            offer_price=None,
            reason=f"Skipped due to visible defects: {', '.join(vision.visible_defects)}.",
        )

    # Mandatory verification checklist before sending a price offer
    if specs is None:
        return ActionDecision(
            action=ActionType.ASK_SPECS,
            offer_price=None,
            reason="No seller specs yet — send verification checklist before pricing.",
        )

    if not specs.available:
        return ActionDecision(
            action=ActionType.SKIP,
            offer_price=None,
            reason="Listing no longer available.",
        )

    missing = missing_required_specs(listing.category, specs)
    if missing:
        return ActionDecision(
            action=ActionType.ASK_SPECS,
            offer_price=None,
            reason=f"Missing required specs before pricing: {', '.join(missing)}.",
        )

    if specs.cosmetic_clean is False:
        return ActionDecision(
            action=ActionType.SKIP,
            offer_price=None,
            reason="Seller confirmed cosmetic damage; fails like-new bar.",
        )

    if specs.battery_health_pct is not None and specs.battery_health_pct < min_battery_pct:
        return ActionDecision(
            action=ActionType.SKIP,
            offer_price=None,
            reason=f"Battery health {specs.battery_health_pct:.1f}% below {min_battery_pct:.0f}% threshold.",
        )

    return None


def enforce_wait_if_nothing_good(decisions: list[ActionDecision]) -> bool:
    """Guardrail #4: Return True when the coordinator should wait instead of settling."""
    actionable = {ActionType.SEND_OFFER, ActionType.SEND_COUNTER, ActionType.LOCK_INSPECTION}
    return not any(d.action in actionable for d in decisions)
