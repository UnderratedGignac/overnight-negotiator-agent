"""Generate the clean morning Buy / Counter / Skip shortlist for human review."""

from __future__ import annotations

from .models import NegotiationOutcome


def render_morning_shortlist(outcomes: list[NegotiationOutcome]) -> str:
    lines = [
        "# Morning Shortlist (Cash-on-Inspection · Human Approval Required)",
        "",
        "| Item | Platform | Ask | Target / Deal | Verdict | Notes |",
        "|---|---|---:|---:|---|---|",
    ]
    for o in outcomes:
        deal = f"${o.recommended_price:.0f}" if o.recommended_price is not None else "—"
        lines.append(
            f"| **{o.item_name}** | {o.platform} | ${o.asking_price:.0f} | {deal} | **{o.verdict}** | {o.summary} |"
        )
    lines.extend(
        [
            "",
            "> **Guardrail:** Zero autonomous checkout or deposits were executed. Review, inspect in person, and pay cash only if hardware matches verified specs.",
        ]
    )
    return "\n".join(lines)
