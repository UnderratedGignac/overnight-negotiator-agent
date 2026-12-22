"""Comp-anchored opening offers and midpoint counter-offer pricing logic."""

from __future__ import annotations

from statistics import median
from .models import ActionDecision, ActionType, Listing, SellerSpecs


def _round_to_5(amount: float) -> float:
    return float(round(amount / 5.0) * 5)


def compute_opening_offer(
    listing: Listing,
    anchor_discount_pct: float = 0.25,
) -> ActionDecision:
    """Compute a disciplined cash opening offer anchored to live comps and budget cap."""
    ceiling = listing.max_budget
    if listing.comp_prices:
        comp_median = median(listing.comp_prices)
        # Never bid above live local market comps
        comp_anchored = _round_to_5(comp_median - 5.0)
        ceiling = min(ceiling, comp_anchored)

    discounted_ask = _round_to_5(listing.asking_price * (1.0 - anchor_discount_pct))
    offer = min(ceiling, discounted_ask) if not listing.comp_prices else min(ceiling, listing.asking_price - 20.0)
    offer = max(5.0, _round_to_5(offer))

    comp_note = (
        f"benchmarked under ${median(listing.comp_prices):.0f} live comps"
        if listing.comp_prices
        else f"anchored {int(anchor_discount_pct * 100)}% below ${listing.asking_price:.0f} ask"
    )
    return ActionDecision(
        action=ActionType.SEND_OFFER,
        offer_price=offer,
        reason=f"Opening cash offer ${offer:.0f} ({comp_note}).",
    )


def compute_counter_offer(
    listing: Listing,
    opening_offer: float,
    specs: SellerSpecs,
) -> ActionDecision:
    """Respond to a seller counter-offer while respecting budget ceiling & inspection gate."""
    seller_price = specs.seller_counter_price
    if seller_price is None:
        return compute_opening_offer(listing)

    has_bonus = len(specs.extra_accessories) > 0
    # Accept conditional cash-on-inspection if seller dropped within our target ceiling
    if seller_price <= listing.max_budget and (
        seller_price <= opening_offer + 50.0 or (has_bonus and seller_price <= listing.asking_price * 0.85)
    ):
        bonus_str = f" + {', '.join(specs.extra_accessories)}" if has_bonus else ""
        return ActionDecision(
            action=ActionType.LOCK_INSPECTION,
            offer_price=seller_price,
            reason=(
                f"Seller dropped from ${listing.asking_price:.0f} to ${seller_price:.0f}{bonus_str} "
                f"— lock cash-on-inspection pickup (human makes final call)."
            ),
            requires_human_approval=True,
        )

    # Split the difference when seller's "last price" is above target
    midpoint = _round_to_5((opening_offer + seller_price) / 2.0)
    if midpoint <= listing.max_budget and midpoint < seller_price:
        return ActionDecision(
            action=ActionType.SEND_COUNTER,
            offer_price=midpoint,
            reason=(
                f"Seller countered ${seller_price:.0f} (vs ${opening_offer:.0f} open) "
                f"— meet in the middle at ${midpoint:.0f} cash."
            ),
        )

    return ActionDecision(
        action=ActionType.SKIP,
        offer_price=None,
        reason=f"Seller's ${seller_price:.0f} counter remains above ${listing.max_budget:.0f} budget cap.",
    )
