"""Dynamic DNS state."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_object, get_str


@dataclass(frozen=True)
class DdnsStatus:
    """Whether DDNS is on, its provider ``mode``, domain and connection state.

    The account password the router returns is left out.
    """

    enabled: bool
    connection_status: str
    mode: str
    domain_name: str

    @classmethod
    def from_api(cls, data: JsonObject) -> DdnsStatus:
        """Build ``DdnsStatus`` from a router payload."""
        info = get_object(data, "ddns_info")
        return cls(
            enabled=get_bool(data, "ddns_enable"),
            connection_status=get_str(info, "connection_status"),
            mode=get_str(info, "mode"),
            domain_name=get_str(info, "domain_name"),
        )
