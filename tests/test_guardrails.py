"""Unit tests verifying every hard guardrail, pricing rule, and anti-spam backoff."""

from datetime import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from overnight_negotiator import (
    ActionDecision,
    ActionType,
    GuardrailViolation,
    Listing,
    SellerSpecs,
    VisionAudit,
    compute_counter_offer,
    compute_next_followup,
    compute_opening_offer,
    evaluate_listing_guardrails,
)
from overnight_negotiator.guardrails import (
    assert_action_allowed,
    enforce_wait_if_nothing_good,
)


class TestOvernightNegotiatorGuardrails(unittest.TestCase):
    def test_payment_actions_are_hard_blocked(self) -> None:
        for forbidden in (
            ActionType.EXECUTE_PAYMENT,
            ActionType.SEND_DEPOSIT,
            ActionType.CONFIRM_BINDING_PURCHASE,
        ):
            with self.assertRaises(GuardrailViolation):
                assert_action_allowed(forbidden)

    def test_vision_mismatch_blocks_overpriced_sony_trap(self) -> None:
        listing = Listing("1", "FB", "camera", "Sony camera", 250, "Sony", max_budget=250)
        vision = VisionAudit("Canon", "PowerShot SX30 IS", False, 2010, fair_value_cap=75.0)
        decision = evaluate_listing_guardrails(listing, vision)
        self.assertIsNotNone(decision)
        self.assertEqual(decision.action, ActionType.SKIP)
        self.assertEqual(decision.offer_price, 75.0)

    def test_laptop_requires_mandatory_specs_before_pricing(self) -> None:
        listing = Listing("2", "FB", "laptop", "ThinkPad L15", 280, "Lenovo", (255.0,))
        vision = VisionAudit("Lenovo", "ThinkPad L15", True)
        partial = SellerSpecs(battery_health_pct=96.3, has_original_charger=None, cosmetic_clean=True)
        decision = evaluate_listing_guardrails(listing, vision, partial)
        self.assertIsNotNone(decision)
        self.assertEqual(decision.action, ActionType.ASK_SPECS)
        self.assertIn("has_original_charger", decision.reason)

    def test_low_battery_laptop_is_skipped(self) -> None:
        listing = Listing("3", "FB", "laptop", "ThinkPad", 260, "Lenovo")
        vision = VisionAudit("Lenovo", "ThinkPad", True)
        specs = SellerSpecs(battery_health_pct=71.0, has_original_charger=True, cosmetic_clean=True)
        decision = evaluate_listing_guardrails(listing, vision, specs)
        self.assertEqual(decision.action, ActionType.SKIP)

    def test_comp_anchored_thinkpad_offer_caps_below_olx_comps(self) -> None:
        listing = Listing("4", "FB", "laptop", "ThinkPad L15", 280, "Lenovo", (255.0, 255.0), 300)
        decision = compute_opening_offer(listing)
        self.assertEqual(decision.action, ActionType.SEND_OFFER)
        self.assertEqual(decision.offer_price, 250.0)

    def test_dji_midpoint_counter_offer(self) -> None:
        listing = Listing("5", "FB", "camera", "DJI Action 2", 160, "DJI", max_budget=135)
        specs = SellerSpecs(lens_clean=True, cosmetic_clean=True, seller_counter_price=140)
        decision = compute_counter_offer(listing, opening_offer=110, specs=specs)
        self.assertEqual(decision.action, ActionType.SEND_COUNTER)
        self.assertEqual(decision.offer_price, 125.0)

    def test_canon_r6_locks_inspection_with_bonus_battery(self) -> None:
        listing = Listing("6", "OLX", "camera", "Canon EOS R6", 950, "Canon", max_budget=850)
        specs = SellerSpecs(
            lens_clean=True,
            cosmetic_clean=True,
            extra_accessories=("1 extra battery",),
            seller_counter_price=800,
        )
        decision = compute_counter_offer(listing, opening_offer=750, specs=specs)
        self.assertEqual(decision.action, ActionType.LOCK_INSPECTION)
        self.assertEqual(decision.offer_price, 800.0)
        self.assertTrue(decision.requires_human_approval)

    def test_midnight_backoff_schedules_morning_followup(self) -> None:
        sched = compute_next_followup(datetime(2026, 12, 6, 23, 51))
        self.assertTrue(sched.should_pause)
        self.assertEqual(sched.next_check_local.hour, 9)
        self.assertEqual(sched.next_check_local.minute, 20)
        self.assertEqual(sched.wait_minutes, 569)

    def test_wait_condition_prevents_settling_when_no_good_deals(self) -> None:
        skips = [
            ActionDecision(ActionType.SKIP, None, "defects"),
            ActionDecision(ActionType.ASK_SPECS, None, "waiting"),
        ]
        self.assertTrue(enforce_wait_if_nothing_good(skips))


if __name__ == "__main__":
    unittest.main()
