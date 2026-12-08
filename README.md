# Overnight Negotiator Agent

An autonomous browser-agent workflow built with Antigravity's `/goal` mode that searches local marketplaces overnight, verifies hardware specs with sellers, negotiates cash-on-inspection prices within a strict budget, schedules its own follow-ups, and produces a morning shortlist—while keeping **payment strictly human-only**.

## Architecture

```mermaid
flowchart LR
    A["10:53 PM Brief\n(One-line goal + $300 ceiling)"] --> B["11:08 PM /goal Coordinator\n(Rule: wait if nothing is good)"]
    B --> C["Browser Agent\n(Marketplace search + spec checks)"]
    C --> D{"Sellers online?"}
    D -- Yes --> E["Verify & Negotiate\n(Battery, dents, charger, RAM/SSD)"]
    D -- No (11:51 PM) --> F["Self-Scheduled Timer\n(Follow-up at 9:21 AM)"]
    E --> G["7:47 AM Shortlist\n(Buy vs. Skip + reasons)"]
    F --> G
    G --> H["Human Decision & Cash Payment\n(No autonomous checkout)"]
```

## Real Overnight Run (6–7 December)

1. **10:53 PM — Brief:** Single message setting the bar: like-new laptop, strictly under `$300`, search anywhere.
2. **11:08 PM — Goal Mode (`/goal`):** Coordinator started with an explicit stop/wait rule: *"wait if no good laptops are found for now"*—preventing it from settling for bad listings just to finish.
3. **11:13 PM – 11:24 PM — Browser Agent:**
   - Searched Facebook Marketplace and OLX Lebanon.
   - Asked every promising seller the same verification checklist before making an offer: battery health `%`, scratches/dents, original charger/box, RAM, SSD, CPU generation, and availability.
   - **ThinkPad L15:** Seller replied at `11:13 PM` (`96.3%` battery, excellent condition, original charger, asking `$280`). Agent offered `$250` cash on inspection at `11:24 PM`.
   - **Filtered out bad listings:** Caught a `"Sony camera"` at `$250` that was actually a 2010 Canon PowerShot SX30 IS (countered `$75`), and a `"never used"` ThinkBook that turned out dented and missing a `$50` SSD.
4. **11:51 PM — Autonomous Backoff:** When sellers went offline, the agent scheduled its own `9h 30m` timer for `9:21 AM` instead of spamming or giving up.
5. **7:47 AM — Morning Shortlist:** Returned a structured Buy / Skip summary for human review and in-person inspection.

## Guardrails

See [GUARDRAILS.md](GUARDRAILS.md) for the four boundaries enforced before running unattended:
1. **Hard stop before money moves** (zero payment/checkout access)
2. **Mandatory verification checklist before pricing**
3. **Scheduled backoff instead of message spam**
4. **Explicit `"wait if nothing is good"` rule**

## Adapting This Workflow

1. **Write the brief as one message with your bar:** condition, price ceiling, where to look.
2. **Enable goal mode (`/goal`) with a wait condition:** tell it to wait rather than settle.
3. **Standardize the seller checklist:** require spec verification before any price offer.
4. **Use scheduled follow-ups:** pause when replies stop instead of polling/spamming.
5. **Keep approval at the action boundary:** review the morning shortlist and handle inspection/payment yourself.

## Privacy & Redaction Note

All seller names, avatars, phone numbers, and unblurred listing screenshots from the original run logs were stripped and never committed to this repository.
