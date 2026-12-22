# Overnight Negotiator Agent

An autonomous AI browser agent workflow that searches local marketplaces overnight, audits listing photos with multimodal vision, benchmarks live local prices, runs a mandatory hardware-verification checklist with sellers, negotiates cash-on-inspection offers, schedules its own anti-spam follow-up timers, and produces a morning shortlist — while keeping **payment strictly human-only**.

> **Watch the 50-second voiced demo:** [YouTube Shorts Demo (`$950 → $800`, `$160 → $125`, `96.3%` battery check)](https://youtube.com/shorts/J7OadFsA91M)

## Architecture

```mermaid
flowchart LR
    A["10:53 PM Brief\n(Quality bar + budget ceiling)"] --> B["11:08 PM Coordinator\n(Rule: wait if nothing is good)"]
    B --> C["Browser Agent\n(Marketplace + OLX search)"]
    C --> D["Vision & Comps Audit\n(Verify photo + live OLX prices)"]
    D --> E{"Seller replies?"}
    E -- Yes --> F["Spec Checklist & Haggle\n(Battery %, dents, charger, cash counter)"]
    E -- No (11:51 PM) --> G["Autonomous Backoff\n(Self-scheduled 9:21 AM timer)"]
    F --> H["7:47 AM Morning Shortlist\n(Buy vs. Skip + reasons)"]
    G --> H
    H --> I["Human Decision & Cash Payment\n(Zero autonomous checkout)"]
```

## Real Verified Run Outcomes

All outcomes below come from live Facebook Marketplace & OLX Lebanon chats (seller names, avatars, phone numbers, and store badges redacted):

| Item | Asking Price | What the Agent Did | Outcome |
|---|---|---|---|
| **Canon EOS R6 (OLX)** | `$950` | Opened at `$750` cash + asked shutter count; seller dropped to `$800 + 1 extra battery` | **Locked `$800 + battery`** (`-$150`) |
| **DJI Action 2 Combo** | `$160` | Verified lens/battery, opened `$110`, seller replied `"Last price $140"`, countered midpoint | **Countered `$125`** (`-$35`) |
| **ThinkPad L15 (Ryzen 5)** | `$280` | Pulled live OLX comps (`$255`), verified `96.3%` battery + original charger | **Offered `$250 cash`** (`-$30`) |
| **"Sony camera" Listing** | `$250` | Multimodal vision caught a **2010 Canon PowerShot SX30 IS** in the photo | **Blocked / Re-priced `$75`** |

## The 4 Guardrails That Mattered Most

The hardest part of an autonomous browser agent isn't clicking buttons — it's deciding what the agent is **not** allowed to do unattended. See [GUARDRAILS.md](GUARDRAILS.md) for the full breakdown:

1. **Hard Stop Before Money Moves:** Zero payment credentials, zero checkout access, cash-on-inspection only.
2. **Mandatory Spec Verification Before Pricing:** Must confirm battery `%`, cosmetic condition, original charger, and RAM/SSD/CPU before making an offer.
3. **Autonomous Backoff Instead of Spam:** When sellers went offline at `11:51 PM`, the agent self-scheduled a single morning follow-up (`9:21 AM`) instead of polling or spamming.
4. **Explicit `"Wait If Nothing Is Good"` Condition:** Prevents goal-oriented agents from relaxing quality constraints just to satisfy task completion.

## Repository Structure

```text
overnight-negotiator-agent/
├── prompts/
│   ├── coordinator_goal.md      # Overnight /goal brief + "wait if nothing is good" rule
│   ├── vision_audit.md          # Multimodal photo-vs-title mismatch audit prompt
│   └── seller_checklist.md      # Mandatory spec verification & polite counter rules
├── src/overnight_negotiator/
│   ├── models.py                # Typed listing, vision audit, spec & decision models
│   ├── guardrails.py            # Deterministic policy gate (hard payment block, spec & vision checks)
│   ├── pricing.py               # Comp-anchored opening offers & midpoint counter-offer math
│   ├── backoff.py               # Quiet-hours anti-spam scheduler (23:51 -> 09:20)
│   └── shortlist.py             # Morning Buy / Counter / Skip shortlist renderer
├── examples/
│   └── sample_run.py            # Replays the 4 anonymized overnight scenarios end-to-end
├── tests/
│   └── test_guardrails.py       # Unit tests for every guardrail & pricing edge case
└── GUARDRAILS.md                # Design rationale behind the 4 non-negotiable boundaries
```

## Quickstart (Zero External Dependencies)

Requires Python 3.10+. Run the anonymized overnight replay and guardrail test suite locally:

```bash
python examples/sample_run.py
python -m unittest discover -s tests -v
```

## Privacy & Redaction Note

All seller names, avatars, phone numbers, personal neighborhoods, and business logos from the original run were permanently stripped and redacted and were never committed to this repository.
