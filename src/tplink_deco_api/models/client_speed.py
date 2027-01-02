"""Live traffic of one client."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int, get_str
from ._utils import normalize_mac


@dataclass(frozen=True)
class ClientSpeed:
    """Current down/up speed of a client, in the router's units (the app shows KB/s).

    ``hardware_nat`` is true when the client's traffic is offloaded to the
    switch chip, which the router cannot measure.
    """

    mac: str
    down_speed: int
    up_speed: int
    hardware_nat: bool

    @classmethod
    def from_api(cls, data: JsonObject) -> ClientSpeed:
        """Build ``ClientSpeed`` from a router payload."""
        return cls(
            mac=normalize_mac(get_str(data, "mac")),
            down_speed=get_int(data, "down_speed"),
            up_speed=get_int(data, "up_speed"),
            hardware_nat=get_bool(data, "in_hnat"),
        )
