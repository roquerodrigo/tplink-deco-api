"""The DHCP server's address pool."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_int, get_str


@dataclass(frozen=True)
class DhcpServer:
    """Pool, gateway and DNS servers the DHCP server hands out."""

    start_ip: str
    end_ip: str
    gateway: str
    dns1: str
    dns2: str
    addresses_in_use: int

    @classmethod
    def from_api(cls, data: JsonObject) -> DhcpServer:
        """Build ``DhcpServer`` from a router payload."""
        return cls(
            start_ip=get_str(data, "start_ip"),
            end_ip=get_str(data, "end_ip"),
            gateway=get_str(data, "gateway"),
            dns1=get_str(data, "dns1"),
            dns2=get_str(data, "dns2"),
            addresses_in_use=get_int(data, "ip_amount_in_use"),
        )
