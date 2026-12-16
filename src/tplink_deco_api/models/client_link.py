"""Which Deco unit a client is attached to, and how well."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int, get_object, get_str, get_str_tuple
from ._utils import normalize_mac


@dataclass(frozen=True)
class ClientLink:
    """A client's Deco (``Device.device_id``) and, on Wi-Fi, its band and signal.

    ``signal_strength`` is in dBm and ``signal_level`` the app's 0-4 bars;
    both are ``None`` for wired clients. ``preferred_device_id`` is the
    unit the client is pinned to, or ``None`` when the router chooses.
    """

    mac: str
    device_id: str
    band: str | None
    signal_strength: int | None
    signal_level: int | None
    preferred_device_id: str | None

    @classmethod
    def from_api(cls, data: JsonObject) -> ClientLink | None:
        """Build ``ClientLink`` from a client entry, or ``None`` when it names no Deco."""
        linked = get_object(data, "linked_device_info")
        device_id = get_str(linked, "device_id")
        if not device_id:
            return None
        bands = get_str_tuple(linked, "connection_type")
        band = bands[0] if bands else None
        strengths = get_object(linked, "signal_strength")
        levels = get_object(linked, "signal_level")
        priority = get_object(data, "link_priority")
        pinned = not get_bool(priority, "device_auto", default=True)
        return cls(
            mac=normalize_mac(get_str(data, "mac")),
            device_id=device_id,
            band=band,
            signal_strength=get_int(strengths, band) if band and band in strengths else None,
            signal_level=get_int(levels, band) if band and band in levels else None,
            preferred_device_id=(get_str(priority, "device_id") or None) if pinned else None,
        )
