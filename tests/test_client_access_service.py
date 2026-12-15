"""Unit tests for ``ClientAccessService`` (TMP client features)."""

from __future__ import annotations

import pytest

from tests._recording_sender import RecordingSender
from tplink_deco_api import (
    AccessControl,
    AllowList,
    AppMessage,
    ClientAccessService,
    ClientLink,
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


def test_get_client_links() -> None:
    # Shape of an X20 v3.0 (firmware 1.4.0) answer to opcode 0x4012.
    service, sender = _service(
        {
            0x4012: {
                "client_list": [
                    {
                        "mac": "40-4C-CA-F7-9A-20",
                        "wire_type": "wireless",
                        "online": True,
                        "linked_device_info": {
                            "device_id": "AAAA",
                            "connection_type": ["band2_4"],
                            "signal_level": {"band5": 0, "band2_4": 3},
                            "signal_strength": {"band5": 0, "band2_4": -54},
                        },
                    },
                    {
                        "mac": "AA-BB-CC-DD-EE-FF",
                        "wire_type": "wired",
                        "online": True,
                        "link_priority": {
                            "band_auto": True,
                            "device_auto": False,
                            "device_id": "AAAA",
                        },
                        "linked_device_info": {"device_id": "BBBB", "connection_type": []},
                    },
                    {"mac": "AA-BB-CC-DD-EE-01", "online": False},
                ]
            }
        }
    )
    assert service.get_client_links() == (
        ClientLink(
            mac="40:4C:CA:F7:9A:20",
            device_id="AAAA",
            band="band2_4",
            signal_strength=-54,
            signal_level=3,
            preferred_device_id=None,
        ),
        ClientLink(
            mac="AA:BB:CC:DD:EE:FF",
            device_id="BBBB",
            band=None,
            signal_strength=None,
            signal_level=None,
            preferred_device_id="AAAA",
        ),
    )
    assert sender.calls == [(0x4012, None)]


_RAW_CLIENT = {
    "mac": "40-4C-CA-F7-9A-20",
    "name": "UGhvbmU=",
    "client_type": "phone",
    "link_priority": {"band_auto": True, "device_auto": True},
}


def test_set_preferred_deco_sends_the_client_back() -> None:
    service, sender = _service({0x4012: {"client_list": [_RAW_CLIENT]}})
    service.set_preferred_deco("40:4c:ca:f7:9a:20", "AAAA")
    assert sender.calls[-1] == (
        0x4013,
        {
            "client_list": [
                {
                    "mac": "40-4C-CA-F7-9A-20",
                    "name": "UGhvbmU=",
                    "client_type": "phone",
                    "link_priority": {"band_auto": True, "device_auto": False, "device_id": "AAAA"},
                }
            ]
        },
    )


def test_clear_preferred_deco() -> None:
    pinned = {
        **_RAW_CLIENT,
        "link_priority": {"band_auto": True, "device_auto": False, "device_id": "AAAA"},
    }
    service, sender = _service({0x4012: {"client_list": [pinned]}})
    service.set_preferred_deco("40:4C:CA:F7:9A:20", None)
    sent = sender.calls[-1][1]["client_list"][0]["link_priority"]  # type: ignore[index]
    assert sent == {"band_auto": True, "device_auto": True}


def test_set_preferred_deco_needs_a_known_client() -> None:
    service, _ = _service({0x4012: {"client_list": []}})
    with pytest.raises(ValueError, match="Failed to set preferred Deco: no client"):
        service.set_preferred_deco("40:4C:CA:F7:9A:20", "AAAA")


def test_set_client_mesh_sends_the_client_back() -> None:
    raw = {**_RAW_CLIENT, "client_mesh": True}
    service, sender = _service({0x4012: {"client_list": [raw]}})
    service.set_client_mesh("40:4C:CA:F7:9A:20", enabled=False)
    assert sender.calls[-1] == (0x4013, {"client_list": [{**raw, "client_mesh": False}]})


def test_set_client_mesh_needs_a_known_client() -> None:
    service, _ = _service({0x4012: {"client_list": []}})
    with pytest.raises(ValueError, match="Failed to set client mesh: no client"):
        service.set_client_mesh("40:4C:CA:F7:9A:20", enabled=True)


def test_set_client_name_sends_the_name_in_base64() -> None:
    service, sender = _service({0x4012: {"client_list": [_RAW_CLIENT]}})
    service.set_client_name("40:4C:CA:F7:9A:20", "Bombilla cocina")
    assert sender.calls[-1] == (
        0x4013,
        {"client_list": [{**_RAW_CLIENT, "name": "Qm9tYmlsbGEgY29jaW5h"}]},
    )


def test_set_client_name_strips_surrounding_spaces() -> None:
    service, sender = _service({0x4012: {"client_list": [_RAW_CLIENT]}})
    service.set_client_name("40:4C:CA:F7:9A:20", "  Lamp ")
    assert sender.calls[-1][1] == {"client_list": [{**_RAW_CLIENT, "name": "TGFtcA=="}]}


def test_set_client_name_refuses_a_blank_name() -> None:
    service, sender = _service({0x4012: {"client_list": [_RAW_CLIENT]}})
    with pytest.raises(ValueError, match="Failed to set client name: the name is empty"):
        service.set_client_name("40:4C:CA:F7:9A:20", "   ")
    assert sender.calls == []


def test_set_client_name_needs_a_known_client() -> None:
    service, _ = _service({0x4012: {"client_list": []}})
    with pytest.raises(ValueError, match="Failed to set client name: no client"):
        service.set_client_name("40:4C:CA:F7:9A:20", "Lamp")
