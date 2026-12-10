"""Duty schedule: which pharmacy is open tonight in each district."""
import json
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

AGADIR = ZoneInfo("Africa/Casablanca")
SHIFT_END_HOUR = 9  # a night shift goes from 20:00 to 09:00 the next day

PHARMACIES = json.loads(
    (Path(__file__).parent / "data" / "pharmacies.json").read_text(encoding="utf-8")
)
DISTRICTS = sorted({p["district"] for p in PHARMACIES})


def shift_date(now: datetime):
    """At 03:00 we are still in the shift that started yesterday evening."""
    if now.hour < SHIFT_END_HOUR:
        return (now - timedelta(days=1)).date()
    return now.date()


def on_duty(district: str, now: datetime | None = None) -> dict:
    """Return the pharmacy on duty. The pharmacies of a district take turns."""
    day = shift_date(now or datetime.now(AGADIR))
    candidates = [p for p in PHARMACIES if p["district"] == district]
    chosen = candidates[day.toordinal() % len(candidates)]
    return {**chosen, "shift_date": day.isoformat(), "hours": "20:00-09:00"}
