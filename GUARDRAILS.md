# Agent Guardrails

The hardest part of an autonomous browser agent isn't clicking buttons—it's deciding what the agent is **not** allowed to do unattended.

## 1. Hard Stop Before Money Moves
- **Rule:** The agent has zero payment credentials, zero checkout access, and cannot commit to irreversible purchases.
- **Why:** Marketplace listings frequently misrepresent condition. Keeping deals cash-on-inspection ensures a human verifies the hardware before any money changes hands.

## 2. Mandatory Spec Verification Before Pricing
- **Rule:** Never make an offer on a listing until the seller confirms:
  - Battery health (`%`)
  - Physical condition (scratches/dents)
  - Original charger / box
  - RAM, SSD, and CPU generation
- **Why:** In our run, this checklist caught a `"never used"` ThinkBook that was dented and missing a `$50` SSD, and a `"Sony camera"` that was actually a 2010 Canon.

## 3. Backoff Instead of Spam
- **Rule:** When a seller stops replying late at night (`11:51 PM`), schedule a single follow-up for business hours (`9:21 AM`) instead of sending repeated pings.
- **Why:** Prevents getting blocked by sellers or flagged by platform anti-spam systems.

## 4. Explicit "Wait If Nothing Is Good" Condition
- **Rule:** If no listings meet the quality/price bar, wait rather than relaxing constraints.
- **Why:** Without an explicit wait rule, goal-oriented agents optimize for task completion—even if that means recommending a bad deal.
