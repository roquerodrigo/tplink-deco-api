"""Unit tests for ``ClientAccessService`` (TMP client features)."""

from __future__ import annotations

import pytest

from tests._recording_sender import RecordingSender
from tplink_deco_api import (
    AccessControl,
    AllowList,
    AppMessage,
    ClientAccessService,
    ClientSpeed,
    DhcpLease,
    NamedClient,
)


def _service(
    results: dict[int, object] | None = None,
) -> tuple[ClientAccessService, RecordingSender]:
    sender = RecordingSender(results, default=True)  # type: ignore[arg-type]
    return ClientAccessService(sender), sender


def test_get_client_speeds() -> None:
    # Shape of an X20 v3.0 (firmware 1.4.0) answer to opcode 0x4014.
    service, sender = _service(
        {
            0x4014: {
                "client_list_speed": [
                    {"mac": "AC-67-84-0B-55-9B", "in_hnat": False, "down_speed": 3, "up_speed": 5},
                    "junk",
                ]
            }
        }
    )
    assert service.get_client_speeds() == (
        ClientSpeed(mac="AC:67:84:0B:55:9B", down_speed=3, up_speed=5, hardware_nat=False),
    )
    assert sender.calls == [(0x4014, None)]


def test_get_client_speed() -> None:
    service, sender = _service(
        {0x4015: {"mac": "AC-67-84-0B-55-9B", "in_hnat": True, "down_speed": 9}}
    )
    assert service.get_client_speed("ac:67:84:0b:55:9b") == ClientSpeed(
        mac="AC:67:84:0B:55:9B", down_speed=9, up_speed=0, hardware_nat=True
    )
    assert sender.calls == [(0x4015, {"mac": "AC-67-84-0B-55-9B"})]
    with pytest.raises(ValueError, match="MAC"):
        service.get_client_speed("nope")


def test_access_control() -> None:
    service, sender = _service(
        {
            0x4401: {
                "access_control_mode": "block_list",
                "guest_network_access": False,
                "new_device_notify": True,
            }
        }
    )
    assert service.get_access_control() == AccessControl(
        mode="block_list", guest_network_access=False, new_device_notify=True
    )
    service.set_access_control(mode="white_list", new_device_notify=False)
    assert sender.calls[1] == (
        0x4402,
        {"access_control_mode": "white_list", "new_device_notify": False},
    )
    with pytest.raises(ValueError, match="Failed to set access control"):
        service.set_access_control()
    with pytest.raises(ValueError, match="mode"):
        service.set_access_control(mode="grey_list")  # type: ignore[arg-type]


def test_allow_list() -> None:
    service, sender = _service(
        {
            0x4403: {
                "client_list": [
                    {"mac": "AA-BB-CC-DD-EE-FF", "name": "UGhvbmU=", "client_type": "phone"}
                ],
                "max_count": 128,
            }
        }
    )
    assert service.get_allow_list() == AllowList(
        clients=(NamedClient(mac="AA:BB:CC:DD:EE:FF", name="Phone", client_type="phone", ip=""),),
        max_count=128,
    )
    service.allow_client("aa:bb:cc:dd:ee:01", "Tablet", "tablet")
    service.disallow_client("AA:BB:CC:DD:EE:01")
    assert sender.calls[1:] == [
        (
            0x4404,
            {
                "client_list": [
                    {"mac": "AA-BB-CC-DD-EE-01", "name": "VGFibGV0", "client_type": "tablet"}
                ]
            },
        ),
        (0x4405, {"client_list": ["AA-BB-CC-DD-EE-01"]}),
    ]


def test_get_ipv6_clients() -> None:
    service, _ = _service(
        {
            0x4234: {
                "client_list": [
                    {"mac": "AA-BB-CC-DD-EE-FF", "name": "", "client_type": "pc", "ip": "fe80::1"}
                ]
            }
        }
    )
    assert service.get_ipv6_clients() == (
        NamedClient(mac="AA:BB:CC:DD:EE:FF", name="", client_type="pc", ip="fe80::1"),
    )


def test_get_dhcp_leases() -> None:
    service, sender = _service(
        {0x423D: {"client_lease": [{"mac": "AA-BB-CC-DD-EE-FF", "ip": "192.168.68.50"}]}}
    )
    assert service.get_dhcp_leases() == (DhcpLease(mac="AA:BB:CC:DD:EE:FF", ip="192.168.68.50"),)
    assert sender.calls == [(0x423D, None)]


def test_get_messages() -> None:
    # Shape of an X20 v3.0 answer to opcode 0x4028.
    content = {"release_date": "2025-08-14", "success": "true", "version": "MS4z"}
    service, _ = _service(
        {
            0x4028: {
                "message_list": [
                    {
                        "timestamp": 1758856979,
                        "message_id": "19f9",
                        "content": content,
                        "type": "auto_update",
                    },
                    {"timestamp": "12", "message_id": "x", "type": "other"},
                ]
            }
        }
    )
    assert service.get_messages() == (
        AppMessage(
            message_id="19f9", message_type="auto_update", timestamp=1758856979, content=content
        ),
        AppMessage(message_id="x", message_type="other", timestamp=12, content={}),
    )


def test_empty_answers() -> None:
    service, _ = _service({0x4014: None, 0x4028: None, 0x423D: None, 0x4234: None, 0x4403: None})
    assert service.get_client_speeds() == ()
    assert service.get_messages() == ()
    assert service.get_dhcp_leases() == ()
    assert service.get_ipv6_clients() == ()
    assert service.get_allow_list() == AllowList(clients=(), max_count=0)
