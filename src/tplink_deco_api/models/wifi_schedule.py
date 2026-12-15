"""Wi-Fi schedule: switch the radios off for part of the day."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int


@dataclass(frozen=True)
class WifiSchedule:
    """When Wi-Fi goes off; ``start``/``end`` are minutes after midnight.

    ``include_band2_4`` says whether the 2.4 GHz band goes off too.
    """

    enabled: bool
    configured: bool
    start: int
    end: int
    include_band2_4: bool

    @classmethod
    def from_api(cls, data: JsonObject) -> WifiSchedule:
        """Build ``WifiSchedule`` from a router payload."""
        return cls(
            enabled=get_bool(data, "enable"),
            configured=get_bool(data, "has_set_wifi_schedule"),
            start=get_int(data, "time_begin"),
            end=get_int(data, "time_end"),
            include_band2_4=get_bool(data, "enable_band2_4"),
        )
