"""Unit tests for ``MeshService`` (TMP device list)."""

from __future__ import annotations

import pytest

from tests._recording_sender import RecordingSender
from tplink_deco_api import Device, DeviceSpeed, MeshService

# Shape of an X20 v3.0 (firmware 1.4.0) answer to opcode 0x400F; ids made up.
_MASTER = {
    "role": "master",
    "device_model": "X20",
    "device_id": "AAAA",
    "device_type": "HOMEWIFISYSTEM",
    "signal_level": {"band5": "0", "band2_4": "0"},
    "hardware_ver": "3.0",
    "ip": "192.168.68.11",
    "bssid_2g": "AA:BB:CC:DD:EE:02",
    "bssid_5g": "AA:BB:CC:DD:EE:03",
    "inet_status": "online",
    "mac": "AA-BB-CC-DD-EE-00",
    "software_ver": "1.4.0 Build 20260507 Rel. 32941",
    "group_status": "connected",
    "nickname": "living_room",
    "product_level": 200,
    "nand_flash": True,
}
_SATELLITE = {
    "role": "slave",
    "device_model": "X50-Outdoor",
    "ip": "192.168.68.20",
    "mac": "AA-BB-CC-DD-EE-FF",
    "custom_nickname": "R2FyZGVu",
    "nickname": "custom",
    "group_status": "connected",
    "signal_level": {"band5": "3", "band2_4": "2"},
}


def test_get_devices() -> None:
    sender = RecordingSender({0x400F: {"device_list": [_MASTER, _SATELLITE, "junk"]}})
    devices = MeshService(sender).get_devices()
    assert sender.calls == [(0x400F, None)]
    assert len(devices) == 2
    master, satellite = devices
    assert isinstance(master, Device)
    assert master.device_ip == "192.168.68.11"
    assert master.mac == "AA:BB:CC:DD:EE:00"
    assert master.role == "master"
    assert master.device_id == "AAAA"
    assert master.software_ver == "1.4.0 Build 20260507 Rel. 32941"
    assert master.inet_status == "online"
    assert satellite.custom_nickname == "Garden"
    assert satellite.signal_level.band5 == "3"


def test_get_devices_with_an_empty_answer() -> None:
    assert MeshService(RecordingSender()).get_devices() == ()


def test_reboot_units() -> None:
    sender = RecordingSender({0x4016: {"reboot_time": 90}})
    assert MeshService(sender).reboot(["AAAA", "BBBB"]) == 90
    assert sender.calls == [
        (0x4016, {"device_list": [{"device_id": "AAAA"}, {"device_id": "BBBB"}]})
    ]


def test_reboot_needs_a_unit() -> None:
    with pytest.raises(ValueError, match="Failed to reboot"):
        MeshService(RecordingSender()).reboot([])


def test_get_device_speeds() -> None:
    # Shape of an X20 v3.0 (firmware 1.4.0) answer to opcode 0x422F.
    sender = RecordingSender(
        {
            0x422F: {
                "device_list_speed": [
                    {"device_id": "AAAA", "in_hnat": False, "down_speed": 169, "up_speed": 98},
                    "junk",
                ]
            }
        }
    )
    assert MeshService(sender).get_device_speeds(["AAAA", "BBBB"]) == (
        DeviceSpeed(device_id="AAAA", down_speed=169, up_speed=98),
    )
    assert sender.calls == [
        (0x422F, {"device_list": [{"device_id": "AAAA"}, {"device_id": "BBBB"}]})
    ]


def test_get_device_speeds_needs_a_unit() -> None:
    with pytest.raises(ValueError, match="Failed to read device speeds"):
        MeshService(RecordingSender()).get_device_speeds([])
