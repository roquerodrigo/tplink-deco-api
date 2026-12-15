"""A routing-table entry."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_str


@dataclass(frozen=True)
class Route:
    """Traffic for ``ip``/``mask`` goes through ``gateway`` on ``interface``.

    System routes have no id or name and are always enabled.
    """

    route_id: str
    name: str
    enabled: bool
    ip: str
    mask: str
    gateway: str
    interface: str

    @classmethod
    def from_api(cls, data: JsonObject) -> Route:
        """Build ``Route`` from a router payload."""
        return cls(
            route_id=get_str(data, "id"),
            name=get_str(data, "name"),
            enabled=get_bool(data, "enable", default=True),
            ip=get_str(data, "ip"),
            mask=get_str(data, "mask"),
            gateway=get_str(data, "gateway"),
            interface=get_str(data, "interface"),
        )
