"""Very small appointment store backed by a JSON file.

This stands in for what would be a real calendar/CRM in production. It is
deliberately simple so the demo is self-contained and needs no external service.
"""

import json
import os
from datetime import date, datetime, timedelta

from . import config

# Slots offered each working day (24h clock). Last weekday drop-off is 16:00.
WEEKDAY_SLOTS = ["08:00", "09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00"]
SATURDAY_SLOTS = ["09:00", "10:00", "11:00", "12:00"]


def _load() -> list[dict]:
    if not os.path.exists(config.BOOKINGS_FILE):
        return []
    with open(config.BOOKINGS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(rows: list[dict]) -> None:
    with open(config.BOOKINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)


def _slots_for(day: date) -> list[str]:
    weekday = day.weekday()  # Mon=0 .. Sun=6
    if weekday == 6:  # Sunday
        return []
    if weekday == 5:  # Saturday
        return SATURDAY_SLOTS
    return WEEKDAY_SLOTS


def available_slots(day_str: str) -> dict:
    """Return the open appointment slots for a given date (YYYY-MM-DD)."""
    try:
        day = datetime.strptime(day_str, "%Y-%m-%d").date()
    except ValueError:
        return {"ok": False, "error": "Date must be in YYYY-MM-DD format."}

    if day < date.today():
        return {"ok": False, "error": "That date is in the past."}

    all_slots = _slots_for(day)
    if not all_slots:
        return {"ok": True, "date": day_str, "slots": [], "note": "Closed on Sundays."}

    taken = {r["time"] for r in _load() if r["date"] == day_str}
    open_slots = [s for s in all_slots if s not in taken]
    return {"ok": True, "date": day_str, "slots": open_slots}


def book(day_str: str, time_str: str, customer: str, car: str, issue: str) -> dict:
    """Book an appointment if the slot is free."""
    avail = available_slots(day_str)
    if not avail.get("ok"):
        return avail
    if time_str not in avail["slots"]:
        return {
            "ok": False,
            "error": f"{time_str} is not available on {day_str}. Open slots: {avail['slots']}",
        }

    rows = _load()
    rows.append(
        {
            "date": day_str,
            "time": time_str,
            "customer": customer,
            "car": car,
            "issue": issue,
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }
    )
    _save(rows)
    return {
        "ok": True,
        "confirmation": f"Booked {customer} ({car}) for {day_str} at {time_str} — {issue}.",
    }


def next_open_days(n: int = 5) -> list[str]:
    """Helper: the next N dates that are not Sundays, as YYYY-MM-DD strings."""
    out, day = [], date.today()
    while len(out) < n:
        if day.weekday() != 6:
            out.append(day.isoformat())
        day += timedelta(days=1)
    return out
