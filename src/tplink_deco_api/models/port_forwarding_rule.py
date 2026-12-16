"""A port-forwarding rule."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_str


@dataclass(frozen=True)
class PortForwardingRule:
    """Traffic to ``external_port`` goes to ``internal_ip:internal_port``.

    Ports are strings because the router accepts ranges such as ``"80-90"``.
    """

    rule_id: str
    service_name: str
    protocol: str
    internal_ip: str
    internal_port: str
    external_port: str

    @classmethod
    def from_api(cls, data: JsonObject) -> PortForwardingRule:
        """Build ``PortForwardingRule`` from a router payload."""
        return cls(
            rule_id=get_str(data, "port_forwarding_id"),
            service_name=get_str(data, "service_name"),
            protocol=get_str(data, "protocol"),
            internal_ip=get_str(data, "internal_ip"),
            internal_port=get_str(data, "internal_port"),
            external_port=get_str(data, "external_port"),
        )
