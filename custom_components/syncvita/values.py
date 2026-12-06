"""Value types stored in Syncvita (weight, steps and so on) and their readings."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import date, datetime


def _latest(_today: date) -> dict[str, str]:
    return {"limit": "1"}


@dataclass(frozen=True, slots=True)
class ValueType:
    """How one value type of /stats is read in detail.

    The GET endpoints differ in their query parameters: /weight and /steps
    return only pending values unless status=all is given, /heart-rate and
    /body-fat filter literally by any status given, /steps and /weight filter
    the day with date_from/date_to, the others with date.
    """

    key: str
    path: str
    field: str
    daily: bool
    params: Callable[[date], dict[str, str]]
    time_fields: tuple[str, ...] = ("time",)


VALUE_TYPES: tuple[ValueType, ...] = (
    ValueType(
        "weight",
        "/weight",
        "weight_kg",
        daily=False,
        params=lambda _today: {"status": "all", "limit": "1"},
    ),
    ValueType("body_fat", "/body-fat", "percentage", daily=False, params=_latest),
    ValueType("heart_rate", "/heart-rate", "bpm", daily=False, params=_latest),
    ValueType("blood_oxygen", "/blood-oxygen", "spo2", daily=False, params=_latest),
    ValueType("blood_sugar", "/blood-sugar", "glucose", daily=False, params=_latest),
    ValueType(
        "steps",
        "/steps",
        "steps",
        daily=True,
        params=lambda today: {
            "status": "all",
            "date_from": today.isoformat(),
            "date_to": today.isoformat(),
            "limit": "1000",
        },
        time_fields=("end_time", "start_time"),
    ),
    ValueType(
        "hydration",
        "/hydration",
        "milliliters",
        daily=True,
        params=lambda today: {"date": today.isoformat(), "limit": "100"},
    ),
)


@dataclass(frozen=True, slots=True)
class ValueReading:
    """Latest value (or today's total) of one value type."""

    value: float | None
    measured_at: datetime | None
    total: int
    day: date
    fetched: datetime
