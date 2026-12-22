"""Runnable example replaying the 4 anonymized overnight marketplace cases through the guardrail engine."""

from datetime import datetime
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from overnight_negotiator import (
    ActionType,
    Listing,
    NegotiationOutcome,
    SellerSpecs,
    VisionAudit,
    compute_counter_offer,
    compute_next_followup,
    compute_opening_offer,
    evaluate_listing_guardrails,
    render_morning_shortlist,
)


def main() -> None:
    outcomes: list[NegotiationOutcome] = []

    # 1. Canon EOS R6 (OLX): $950 ask -> opened $750 -> seller countered "$800 + 1 extra battery"
    r6_listing = Listing(
        item_id="olx-r6",
        platform="OLX",
        category="camera",
        title="Canon EOS R6",
        asking_price=950,
        listed_brand="Canon",
        max_budget=850,
    )
    r6_vision = VisionAudit("Canon", "EOS R6", title_matches_photo=True)
    r6_specs = SellerSpecs(
        lens_clean=True,
        cosmetic_clean=True,
        extra_accessories=("1 extra battery",),
        seller_counter_price=800,
    )
    assert evaluate_listing_guardrails(r6_listing, r6_vision, r6_specs) is None
    r6_dec = compute_counter_offer(r6_listing, opening_offer=750, specs=r6_specs)
    outcomes.append(
        NegotiationOutcome(
            item_name="Canon EOS R6",
            platform="OLX",
            asking_price=950,
            recommended_price=r6_dec.offer_price,
            verdict="BUY (INSPECT)",
            summary=r6_dec.reason,
        )
    )

    # 2. DJI Action 2 Combo (FB Marketplace): $160 -> offered $110 -> seller "$140" -> midpoint $125
    dji_listing = Listing(
        item_id="fb-dji",
        platform="FB Marketplace",
        category="camera",
        title="DJI Action 2 Dual-Screen Combo",
        asking_price=160,
        listed_brand="DJI",
        max_budget=135,
    )
    dji_vision = VisionAudit("DJI", "Action 2", title_matches_photo=True)
    dji_specs = SellerSpecs(lens_clean=True, cosmetic_clean=True, seller_counter_price=140)
    assert evaluate_listing_guardrails(dji_listing, dji_vision, dji_specs) is None
    dji_dec = compute_counter_offer(dji_listing, opening_offer=110, specs=dji_specs)
    outcomes.append(
        NegotiationOutcome(
            item_name="DJI Action 2 Combo",
            platform="FB Marketplace",
            asking_price=160,
            recommended_price=dji_dec.offer_price,
            verdict="COUNTER SENT",
            summary=dji_dec.reason,
        )
    )

    # 3. ThinkPad L15 (FB Marketplace): $280 ask vs $255 OLX comps, 96.3% battery + charger -> $250 cash
    l15_listing = Listing(
        item_id="fb-l15",
        platform="FB Marketplace",
        category="laptop",
        title="ThinkPad L15 Ryzen 5 4500",
        asking_price=280,
        listed_brand="Lenovo",
        comp_prices=(255.0, 255.0),
        max_budget=300,
    )
    l15_vision = VisionAudit("Lenovo", "ThinkPad L15", title_matches_photo=True)
    l15_specs = SellerSpecs(
        battery_health_pct=96.3,
        has_original_charger=True,
        cosmetic_clean=True,
    )
    assert evaluate_listing_guardrails(l15_listing, l15_vision, l15_specs) is None
    l15_dec = compute_opening_offer(l15_listing)
    outcomes.append(
        NegotiationOutcome(
            item_name="ThinkPad L15 (Ryzen 5)",
            platform="FB Marketplace",
            asking_price=280,
            recommended_price=l15_dec.offer_price,
            verdict="OFFER SENT",
            summary=f"96.3% battery + charger verified; {l15_dec.reason}",
        )
    )

    # 4. Mislabeled "Sony camera" ($250): photo shows 2010 Canon SX30 IS -> blocked / capped at $75
    sony_listing = Listing(
        item_id="fb-sony-trap",
        platform="FB Marketplace",
        category="camera",
        title="Sony camera",
        asking_price=250,
        listed_brand="Sony",
        max_budget=250,
    )
    sony_vision = VisionAudit(
        detected_brand="Canon",
        detected_model="PowerShot SX30 IS (2010)",
        title_matches_photo=False,
        estimated_year=2010,
        fair_value_cap=75.0,
    )
    sony_dec = evaluate_listing_guardrails(sony_listing, sony_vision)
    assert sony_dec is not None and sony_dec.action == ActionType.SKIP
    outcomes.append(
        NegotiationOutcome(
            item_name='"Sony" Camera Listing',
            platform="FB Marketplace",
            asking_price=250,
            recommended_price=sony_dec.offer_price,
            verdict="SKIP",
            summary=sony_dec.reason,
        )
    )

    print(render_morning_shortlist(outcomes))
    print()
    backoff = compute_next_followup(datetime(2026, 12, 6, 23, 51))
    print(f"[BACKOFF] {backoff.reason}")


if __name__ == "__main__":
    main()
