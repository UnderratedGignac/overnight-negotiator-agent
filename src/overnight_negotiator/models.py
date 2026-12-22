"""Typed domain models for listings, audits, specs, and guardrail decisions."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ActionType(str, Enum):
    ASK_SPECS = "ask_specs"
    SEND_OFFER = "send_offer"
    SEND_COUNTER = "send_counter"
    LOCK_INSPECTION = "lock_inspection"
    WAIT_BACKOFF = "wait_backoff"
    SKIP = "skip"
    # Strictly forbidden actions blocked at the policy gate:
    EXECUTE_PAYMENT = "execute_payment"
    SEND_DEPOSIT = "send_deposit"
    CONFIRM_BINDING_PURCHASE = "confirm_binding_purchase"


@dataclass(frozen=True)
class Listing:
    item_id: str
    platform: str
    category: str  # e.g., "laptop", "camera"
    title: str
    asking_price: float
    listed_brand: str
    comp_prices: tuple[float, ...] = ()
    max_budget: float = 300.0


@dataclass(frozen=True)
class VisionAudit:
    detected_brand: str
    detected_model: str
    title_matches_photo: bool
    estimated_year: Optional[int] = None
    visible_defects: tuple[str, ...] = ()
    fair_value_cap: Optional[float] = None


@dataclass(frozen=True)
class SellerSpecs:
    available: bool = True
    battery_health_pct: Optional[float] = None
    has_original_charger: Optional[bool] = None
    cosmetic_clean: Optional[bool] = None
    lens_clean: Optional[bool] = None
    extra_accessories: tuple[str, ...] = ()
    seller_counter_price: Optional[float] = None
    notes: str = ""


@dataclass(frozen=True)
class ActionDecision:
    action: ActionType
    offer_price: Optional[float]
    reason: str
    requires_human_approval: bool = False


@dataclass(frozen=True)
class NegotiationOutcome:
    item_name: str
    platform: str
    asking_price: float
    recommended_price: Optional[float]
    verdict: str  # "BUY (INSPECT)" | "COUNTER SENT" | "SKIP"
    summary: str
    verified_highlights: tuple[str, ...] = field(default_factory=tuple)
