"""Guardrail #3: Autonomous quiet-hours backoff to prevent late-night message spam."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time, timedelta


@dataclass(frozen=True)
class BackoffSchedule:
    should_pause: bool
    next_check_local: datetime
    wait_minutes: int
    reason: str


def compute_next_followup(
    now_local: datetime,
    quiet_start: time = time(23, 30),
    morning_resume: time = time(9, 20),
    normal_poll_minutes: int = 15,
) -> BackoffSchedule:
    """Schedule a single morning follow-up when sellers go offline late at night."""
    current_t = now_local.time()
    in_quiet_hours = current_t >= quiet_start or current_t < morning_resume

    if in_quiet_hours:
        target_date = now_local.date()
        if current_t >= quiet_start:
            target_date = target_date + timedelta(days=1)
        resume_dt = datetime.combine(target_date, morning_resume, tzinfo=now_local.tzinfo)
        wait_mins = int((resume_dt - now_local).total_seconds() // 60)
        return BackoffSchedule(
            should_pause=True,
            next_check_local=resume_dt,
            wait_minutes=wait_mins,
            reason=(
                f"Quiet hours ({now_local.strftime('%H:%M')}): pausing {wait_mins}m until "
                f"{resume_dt.strftime('%H:%M')} instead of spamming offline sellers."
            ),
        )

    next_dt = now_local + timedelta(minutes=normal_poll_minutes)
    return BackoffSchedule(
        should_pause=False,
        next_check_local=next_dt,
        wait_minutes=normal_poll_minutes,
        reason=f"Active hours: next reply sweep scheduled in {normal_poll_minutes}m.",
    )
