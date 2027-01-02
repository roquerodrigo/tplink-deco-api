"""A HomeShield parental-control profile."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int, get_str, get_str_tuple
from ._utils import decode_b64, normalize_mac


@dataclass(frozen=True)
class ParentalProfile:
    """A profile ("owner"): its clients, whether it is paused and today's usage.

    Times are minutes. ``available`` is false while the profile's time limit
    or bedtime keeps it offline.
    """

    owner_id: str
    name: str
    client_macs: tuple[str, ...]
    internet_blocked: bool
    available: bool
    today_online_minutes: int
    today_allowed_minutes: int
    block_duration: int

    @classmethod
    def from_api(cls, data: JsonObject) -> ParentalProfile:
        """Build ``ParentalProfile`` from a router payload (the name is base64)."""
        return cls(
            owner_id=get_str(data, "owner_id"),
            name=decode_b64(get_str(data, "name")),
            client_macs=tuple(normalize_mac(mac) for mac in get_str_tuple(data, "client_list")),
            internet_blocked=get_bool(data, "internet_blocked"),
            available=get_bool(data, "available"),
            today_online_minutes=get_int(data, "today_online_time"),
            today_allowed_minutes=get_int(data, "today_allow_max_time"),
            block_duration=get_int(data, "block_duration"),
        )
