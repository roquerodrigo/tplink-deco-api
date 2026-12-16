"""LED switch and night mode of the Deco units."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int


@dataclass(frozen=True)
class LedSettings:
    """Whether the LEDs are on, and the night window that turns them off.

    ``night_start`` and ``night_end`` are minutes after midnight.
    """

    enabled: bool
    night_mode: bool
    night_start: int
    night_end: int

    @classmethod
    def from_api(cls, data: JsonObject) -> LedSettings:
        """Build ``LedSettings`` from a router payload."""
        return cls(
            enabled=get_bool(data, "enable"),
            night_mode=get_bool(data, "enable_night_mode"),
            night_start=get_int(data, "time_begin"),
            night_end=get_int(data, "time_end"),
        )
