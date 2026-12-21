"""WPS state of one Deco unit."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int, get_str


@dataclass(frozen=True)
class WpsNode:
    """WPS on one unit: ``state`` is ``idle``, ``scanning``, … and times are seconds."""

    device_id: str
    state: str
    client_accessed: bool
    remaining_time: int
    last_error_code: int

    @classmethod
    def from_api(cls, data: JsonObject) -> WpsNode:
        """Build ``WpsNode`` from a router payload (the router spells it ``remaing_time``)."""
        return cls(
            device_id=get_str(data, "device_id"),
            state=get_str(data, "wps_state"),
            client_accessed=get_bool(data, "client_accessed"),
            remaining_time=get_int(data, "remaing_time", get_int(data, "remaining_time")),
            last_error_code=get_int(data, "last_error_code"),
        )
