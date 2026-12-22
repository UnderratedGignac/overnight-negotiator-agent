# Coordinator Goal Prompt (Sanitized)

Use this as the top-level coordinator instruction for an overnight autonomous search-and-negotiation loop.

```text
Goal: Find a clean, like-new {{ITEM_CATEGORY}} strictly under ${{MAX_BUDGET_USD}} cash on local marketplaces ({{PLATFORMS}}).

Hard Rules:
1. WAIT IF NOTHING IS GOOD: If no active listings meet the quality, condition, and price bar, DO NOT lower standards or recommend mediocre listings just to finish. Wait and re-scan later.
2. VISION BEFORE MESSAGING: Inspect every listing's actual photos before opening a chat. Reject or re-price listings where the photo contradicts the title (wrong brand, older generation, visible dents/cracks).
3. COMPS BEFORE OFFERING: Pull at least 2 active comparable listings for the same model/tier to establish a real local market ceiling before sending any cash offer.
4. SPEC CHECKLIST FIRST: Never quote a price until the seller answers the mandatory verification checklist (condition, battery %, original charger/box, key specs).
5. ANTI-SPAM BACKOFF: Never double-text or nag sellers late at night. If no replies arrive after 23:30 local time, schedule a single follow-up for the next morning (~09:20) and pause.
6. HUMAN-ONLY PAYMENT: Never pay, enter card details, reserve via deposit, or lock an irreversible purchase. Every negotiated offer is strictly cash-on-inspection pending human approval.

Deliverable (Morning Shortlist):
Return a structured Buy / Counter / Skip table with:
- Item & asking price
- Verified specs & live market comp
- Current negotiated price
- Explicit recommendation and next human action
```
