"""Live traffic through one Deco unit."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_int, get_str


@dataclass(frozen=True)
class DeviceSpeed:
    """Current down/up speed of a Deco unit, in the router's units (the app shows KB/s)."""

    device_id: str
    down_speed: int
    up_speed: int

    @classmethod
    def from_api(cls, data: JsonObject) -> DeviceSpeed:
        """Build ``DeviceSpeed`` from a router payload."""
        return cls(
            device_id=get_str(data, "device_id"),
            down_speed=get_int(data, "down_speed"),
            up_speed=get_int(data, "up_speed"),
        )
