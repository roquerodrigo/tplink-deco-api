"""A client as the router lists it in allow lists and IPv6 tables."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_str
from ._utils import decode_b64, normalize_mac


@dataclass(frozen=True)
class NamedClient:
    """A client's MAC, name, category and (when listed) IP address."""

    mac: str
    name: str
    client_type: str
    ip: str

    @classmethod
    def from_api(cls, data: JsonObject) -> NamedClient:
        """Build ``NamedClient`` from a router payload (names are base64)."""
        return cls(
            mac=normalize_mac(get_str(data, "mac")),
            name=decode_b64(get_str(data, "name")),
            client_type=get_str(data, "client_type"),
            ip=get_str(data, "ip"),
        )
