"""An address the DHCP server has handed out."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_str
from ._utils import normalize_mac


@dataclass(frozen=True)
class DhcpLease:
    """A client's MAC and the IPv4 address it leased."""

    mac: str
    ip: str

    @classmethod
    def from_api(cls, data: JsonObject) -> DhcpLease:
        """Build ``DhcpLease`` from a router payload."""
        return cls(mac=normalize_mac(get_str(data, "mac")), ip=get_str(data, "ip"))
