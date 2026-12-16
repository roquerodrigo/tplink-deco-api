"""HomeShield "family time": pause the internet for chosen clients."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int, get_str_tuple
from ._utils import normalize_mac


@dataclass(frozen=True)
class FamilyTime:
    """Whether family time is running, for how long and for which clients.

    ``end_timestamp`` is Unix time; minutes are as the router reports them.
    """

    enabled: bool
    minutes: int
    client_macs: tuple[str, ...]
    end_timestamp: int
    remaining_minutes: int

    @classmethod
    def from_api(cls, data: JsonObject) -> FamilyTime:
        """Build ``FamilyTime`` from a router payload (``enable`` may be a string)."""
        return cls(
            enabled=get_bool(data, "enable"),
            minutes=get_int(data, "time"),
            client_macs=tuple(normalize_mac(mac) for mac in get_str_tuple(data, "client_list")),
            end_timestamp=get_int(data, "end_timestamp"),
            remaining_minutes=get_int(data, "remaining_time"),
        )
