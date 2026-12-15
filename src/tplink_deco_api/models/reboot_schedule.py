"""Scheduled reboot of the mesh."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int, get_object, get_str


@dataclass(frozen=True)
class RebootSchedule:
    """When the mesh reboots by itself.

    ``mode`` is ``every_day`` or ``every_week``; ``time`` is minutes after
    midnight and ``day`` the weekday as the router counts it (``None`` when
    the router sends none).
    """

    enabled: bool
    mode: str
    time: int
    day: int | None

    @classmethod
    def from_api(cls, data: JsonObject) -> RebootSchedule:
        """Build ``RebootSchedule`` from a router payload."""
        setting = get_object(data, "setting")
        return cls(
            enabled=get_bool(data, "enable"),
            mode=get_str(setting, "mode"),
            time=get_int(setting, "time"),
            day=get_int(setting, "day") if "day" in setting else None,
        )
