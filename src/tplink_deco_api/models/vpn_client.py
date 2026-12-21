"""The router's VPN client."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_object, get_str, get_str_tuple
from ._utils import normalize_mac


@dataclass(frozen=True)
class VpnClient:
    """Whether the VPN client is on, its kill switch, server and which clients use it.

    ``access_type`` is ``list`` (only ``client_macs``) or the router's other
    modes.
    """

    enabled: bool
    kill_switch: bool
    server_id: str
    access_type: str
    client_macs: tuple[str, ...]

    @classmethod
    def from_api(cls, data: JsonObject) -> VpnClient:
        """Build ``VpnClient`` from a router payload."""
        access = get_object(data, "client_access")
        return cls(
            enabled=get_bool(data, "enable"),
            kill_switch=get_bool(data, "kill_enable"),
            server_id=get_str(get_object(data, "server_setting"), "id"),
            access_type=get_str(access, "type"),
            client_macs=tuple(normalize_mac(mac) for mac in get_str_tuple(access, "client_list")),
        )
