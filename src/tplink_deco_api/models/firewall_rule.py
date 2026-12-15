"""An IPv6 firewall opening."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_int, get_str


@dataclass(frozen=True)
class FirewallRule:
    """Inbound IPv6 traffic to ``ip:port`` over ``protocol`` is let through."""

    rule_id: str
    name: str
    ip: str
    port: int
    protocol: str

    @classmethod
    def from_api(cls, data: JsonObject) -> FirewallRule:
        """Build ``FirewallRule`` from a router payload."""
        return cls(
            rule_id=get_str(data, "id"),
            name=get_str(data, "name"),
            ip=get_str(data, "ip"),
            port=get_int(data, "port"),
            protocol=get_str(data, "protocol"),
        )
