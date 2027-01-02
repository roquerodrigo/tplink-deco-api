"""Unit tests for ``RouterService`` (TMP router-mode services)."""

from __future__ import annotations

import pytest

from tests._recording_sender import RecordingSender
from tplink_deco_api import (
    DdnsStatus,
    DhcpServer,
    FirewallRule,
    IptvSettings,
    PortForwardingRule,
    Route,
    RouterService,
    StaticRoutes,
    VpnClient,
)

_DEFAULT_ROUTE = "0.0.0.0"  # noqa: S104 - a default route in test data, not a bind address


def _service(results: dict[int, object] | None = None) -> tuple[RouterService, RecordingSender]:
    sender = RecordingSender(results, default=True)  # type: ignore[arg-type]
    return RouterService(sender), sender


@pytest.mark.parametrize(
    ("getter", "setter", "get_opcode", "set_opcode"),
    [
        ("get_upnp", "set_upnp", 0x424A, 0x424B),
        ("get_sip_alg", "set_sip_alg", 0x421D, 0x421E),
        ("get_smart_dhcp", "set_smart_dhcp", 0x4092, 0x4093),
        ("get_monthly_report", "set_monthly_report", 0x4222, 0x4223),
    ],
)
def test_switches(getter: str, setter: str, get_opcode: int, set_opcode: int) -> None:
    service, sender = _service({get_opcode: {"enable": True}})
    assert getattr(service, getter)() is True
    getattr(service, setter)(enabled=False)
    assert sender.calls == [(get_opcode, None), (set_opcode, {"enable": False})]


def test_dhcp_server() -> None:
    # Shape of an X20 v3.0 (firmware 1.4.0) answer to opcode 0x4213.
    service, _ = _service(
        {
            0x4213: {
                "ip_amount_in_use": 3,
                "end_ip": "192.168.71.250",
                "dns2": "",
                "dns1": "1.1.1.1",
                "start_ip": "192.168.68.50",
                "gateway": "192.168.68.1",
            }
        }
    )
    assert service.get_dhcp_server() == DhcpServer(
        start_ip="192.168.68.50",
        end_ip="192.168.71.250",
        gateway="192.168.68.1",
        dns1="1.1.1.1",
        dns2="",
        addresses_in_use=3,
    )


def test_port_forwarding() -> None:
    service, _ = _service(
        {
            0x40B0: {
                "port_forwarding_list_max_count": 64,
                "port_forwarding_list": [
                    {
                        "port_forwarding_id": "1",
                        "service_name": "web",
                        "protocol": "tcp",
                        "internal_ip": "192.168.68.5",
                        "internal_port": "80",
                        "external_port": "8080",
                    }
                ],
            }
        }
    )
    rules, max_count = service.get_port_forwarding()
    assert max_count == 64
    assert rules == (
        PortForwardingRule(
            rule_id="1",
            service_name="web",
            protocol="tcp",
            internal_ip="192.168.68.5",
            internal_port="80",
            external_port="8080",
        ),
    )


def test_ddns() -> None:
    # Shape of an X20 v3.0 answer to opcode 0x40D0, plus a configured entry.
    service, _ = _service(
        {
            0x40D0: {
                "ddns_enable": True,
                "ddns_info": {
                    "connection_status": "success",
                    "mode": "tplink",
                    "domain_name": "home.tplinkdns.com",
                    "password": "secret",
                },
                "ap_changed": False,
            }
        }
    )
    assert service.get_ddns() == DdnsStatus(
        enabled=True, connection_status="success", mode="tplink", domain_name="home.tplinkdns.com"
    )


def test_routes() -> None:
    service, _ = _service(
        {
            0x4294: {
                "route_static_list": [
                    {
                        "id": "1",
                        "name": "nas",
                        "enable": True,
                        "ip": "10.0.0.0",
                        "mask": "255.0.0.0",
                        "gateway": "192.168.68.2",
                        "interface": "lan",
                    }
                ],
                "max_count": 32,
                "interface": ["lan", "wan"],
            },
            0x4298: {
                "route_system_list": [
                    {
                        "gateway": "192.168.68.1",
                        "mask": _DEFAULT_ROUTE,
                        "interface": "lan",
                        "ip": _DEFAULT_ROUTE,
                    }
                ]
            },
        }
    )
    assert service.get_static_routes() == StaticRoutes(
        routes=(
            Route(
                route_id="1",
                name="nas",
                enabled=True,
                ip="10.0.0.0",
                mask="255.0.0.0",
                gateway="192.168.68.2",
                interface="lan",
            ),
        ),
        max_count=32,
        interfaces=("lan", "wan"),
    )
    assert service.get_system_routes() == (
        Route(
            route_id="",
            name="",
            enabled=True,
            ip=_DEFAULT_ROUTE,
            mask=_DEFAULT_ROUTE,
            gateway="192.168.68.1",
            interface="lan",
        ),
    )


def test_iptv() -> None:
    # Shape of an X20 v3.0 answer to opcode 0x4224.
    service, _ = _service(
        {
            0x4224: {
                "type": "normal",
                "vlan_id": "0",
                "iptv_port": {"port_mode": "WAN"},
                "vlan_priority": "0",
                "enable": False,
            }
        }
    )
    assert service.get_iptv() == IptvSettings(
        enabled=False, iptv_type="normal", vlan_id=0, vlan_priority=0, port_mode="WAN"
    )


def test_ipv6_firewall() -> None:
    service, _ = _service(
        {
            0x4230: {
                "firewall_list_limit": 32,
                "firewall_list": [
                    {"id": "1", "name": "ssh", "ip": "fe80::2", "port": 22, "protocol": "tcp"}
                ],
            }
        }
    )
    rules, limit = service.get_ipv6_firewall()
    assert limit == 32
    assert rules == (FirewallRule(rule_id="1", name="ssh", ip="fe80::2", port=22, protocol="tcp"),)


def test_vpn_client() -> None:
    # Shape of an X20 v3.0 answer to opcode 0x4370.
    service, _ = _service(
        {
            0x4370: {
                "enable": False,
                "kill_enable": False,
                "client_access": {"client_list": ["AA-BB-CC-DD-EE-FF"], "type": "list"},
                "server_setting": {"id": ""},
            }
        }
    )
    assert service.get_vpn_client() == VpnClient(
        enabled=False,
        kill_switch=False,
        server_id="",
        access_type="list",
        client_macs=("AA:BB:CC:DD:EE:FF",),
    )
