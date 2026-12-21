"""IPTV / VLAN settings of the WAN port."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int, get_object, get_str


@dataclass(frozen=True)
class IptvSettings:
    """Whether IPTV is on, its profile ``iptv_type`` and VLAN tagging."""

    enabled: bool
    iptv_type: str
    vlan_id: int
    vlan_priority: int
    port_mode: str

    @classmethod
    def from_api(cls, data: JsonObject) -> IptvSettings:
        """Build ``IptvSettings`` from a router payload (numbers may be strings)."""
        return cls(
            enabled=get_bool(data, "enable"),
            iptv_type=get_str(data, "type"),
            vlan_id=get_int(data, "vlan_id"),
            vlan_priority=get_int(data, "vlan_priority"),
            port_mode=get_str(get_object(data, "iptv_port"), "port_mode"),
        )
