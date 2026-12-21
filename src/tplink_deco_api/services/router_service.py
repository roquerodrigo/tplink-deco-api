"""Router-mode services the app reads and switches over TMP.

They only act when the main Deco runs in router mode; in access-point mode
the router still answers but the settings have no effect.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .._json import get_bool, get_int
from ..models.ddns_status import DdnsStatus
from ..models.dhcp_server import DhcpServer
from ..models.firewall_rule import FirewallRule
from ..models.iptv_settings import IptvSettings
from ..models.port_forwarding_rule import PortForwardingRule
from ..models.route import Route
from ..models.static_routes import StaticRoutes
from ..models.vpn_client import VpnClient
from ._tmp import as_object, as_objects

if TYPE_CHECKING:
    from ._tmp import TmpRequestSender

OPCODE_SMART_DHCP_GET = 0x4092
OPCODE_SMART_DHCP_SET = 0x4093
OPCODE_PORT_FORWARDING = 0x40B0
OPCODE_DDNS = 0x40D0
OPCODE_DHCP_SERVER = 0x4213
OPCODE_SIP_ALG_GET = 0x421D
OPCODE_SIP_ALG_SET = 0x421E
OPCODE_MONTHLY_REPORT_GET = 0x4222
OPCODE_MONTHLY_REPORT_SET = 0x4223
OPCODE_IPTV = 0x4224
OPCODE_IPV6_FIREWALL = 0x4230
OPCODE_UPNP_GET = 0x424A
OPCODE_UPNP_SET = 0x424B
OPCODE_STATIC_ROUTES = 0x4294
OPCODE_SYSTEM_ROUTES = 0x4298
OPCODE_VPN_CLIENT = 0x4370


class RouterService:
    """UPnP, SIP ALG, smart DHCP, reports, and the router's NAT/routing tables."""

    def __init__(self, send: TmpRequestSender) -> None:
        self._send = send

    def get_upnp(self) -> bool:
        """Return whether UPnP is on."""
        return self._get_switch(OPCODE_UPNP_GET)

    def set_upnp(self, *, enabled: bool) -> None:
        """Turn UPnP on or off."""
        self._send(OPCODE_UPNP_SET, {"enable": enabled})

    def get_sip_alg(self) -> bool:
        """Return whether the SIP ALG is on."""
        return self._get_switch(OPCODE_SIP_ALG_GET)

    def set_sip_alg(self, *, enabled: bool) -> None:
        """Turn the SIP ALG on or off."""
        self._send(OPCODE_SIP_ALG_SET, {"enable": enabled})

    def get_smart_dhcp(self) -> bool:
        """Return whether smart DHCP (automatic address pool) is on."""
        return self._get_switch(OPCODE_SMART_DHCP_GET)

    def set_smart_dhcp(self, *, enabled: bool) -> None:
        """Turn smart DHCP on or off."""
        self._send(OPCODE_SMART_DHCP_SET, {"enable": enabled})

    def get_monthly_report(self) -> bool:
        """Return whether the app's monthly network report is on."""
        return self._get_switch(OPCODE_MONTHLY_REPORT_GET)

    def set_monthly_report(self, *, enabled: bool) -> None:
        """Turn the monthly network report on or off."""
        self._send(OPCODE_MONTHLY_REPORT_SET, {"enable": enabled})

    def get_dhcp_server(self) -> DhcpServer:
        """Return the DHCP server's pool and DNS servers."""
        return DhcpServer.from_api(as_object(self._send(OPCODE_DHCP_SERVER, None)))

    def get_port_forwarding(self) -> tuple[tuple[PortForwardingRule, ...], int]:
        """Return the port-forwarding rules and how many the router accepts."""
        result = as_object(self._send(OPCODE_PORT_FORWARDING, None))
        rules = tuple(
            PortForwardingRule.from_api(item)
            for item in as_objects(result.get("port_forwarding_list"))
        )
        return rules, get_int(result, "port_forwarding_list_max_count")

    def get_ddns(self) -> DdnsStatus:
        """Return the dynamic-DNS state."""
        return DdnsStatus.from_api(as_object(self._send(OPCODE_DDNS, None)))

    def get_static_routes(self) -> StaticRoutes:
        """Return the user's static routes."""
        return StaticRoutes.from_api(as_object(self._send(OPCODE_STATIC_ROUTES, None)))

    def get_system_routes(self) -> tuple[Route, ...]:
        """Return the routes the router built by itself."""
        result = as_object(self._send(OPCODE_SYSTEM_ROUTES, None))
        return tuple(Route.from_api(item) for item in as_objects(result.get("route_system_list")))

    def get_iptv(self) -> IptvSettings:
        """Return the IPTV / VLAN settings."""
        return IptvSettings.from_api(as_object(self._send(OPCODE_IPTV, None)))

    def get_ipv6_firewall(self) -> tuple[tuple[FirewallRule, ...], int]:
        """Return the IPv6 firewall openings and how many the router accepts."""
        result = as_object(self._send(OPCODE_IPV6_FIREWALL, None))
        rules = tuple(
            FirewallRule.from_api(item) for item in as_objects(result.get("firewall_list"))
        )
        return rules, get_int(result, "firewall_list_limit")

    def get_vpn_client(self) -> VpnClient:
        """Return the VPN client's state."""
        return VpnClient.from_api(as_object(self._send(OPCODE_VPN_CLIENT, None)))

    def _get_switch(self, opcode: int) -> bool:
        return get_bool(as_object(self._send(opcode, None)), "enable")
