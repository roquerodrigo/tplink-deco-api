"""Unit tests for ``FirmwareService`` (TMP firmware and maintenance)."""

from __future__ import annotations

import pytest

from tests._recording_sender import RecordingSender
from tplink_deco_api import (
    AutoUpdate,
    FirmwareService,
    FirmwareUpdate,
    RebootSchedule,
    UpgradeProgress,
    UpgradeSync,
)


def _service(results: dict[int, object] | None = None) -> tuple[FirmwareService, RecordingSender]:
    sender = RecordingSender(results, default=True)  # type: ignore[arg-type]
    return FirmwareService(sender), sender


# Shape of an X20 v3.0 (firmware 1.4.0) answer to opcode 0x4301; ids made up.
_FW = {
    "name": "WDIw",
    "need_to_download": False,
    "release_date": "2025-12-22",
    "device_id_list": ["AAAA", 5],
    "release_note": "Rml4ZXM=",
    "download_url": "",
    "hw_id": "094A",
    "check_status": True,
    "need_to_upgrade": True,
    "oem_id": "0C6A",
    "version": "MS40LjAgQnVpbGQgMjAyNTEyMjIgUmVsLiA0NTM0Mw==",
    "device_model": "X1500",
    "need_force_upgrade": False,
    "file_size": 1234,
    "type": 0,
}


def test_get_firmware_updates() -> None:
    service, sender = _service({0x4301: {"fw_list": [_FW, "junk"]}})
    assert service.get_firmware_updates() == (
        FirmwareUpdate(
            device_model="X1500",
            name="X20",
            version="1.4.0 Build 20251222 Rel. 45343",
            hw_id="094A",
            oem_id="0C6A",
            need_to_upgrade=True,
            need_force_upgrade=False,
            need_to_download=False,
            release_date="2025-12-22",
            release_note="Fixes",
            file_size=1234,
            device_ids=("AAAA",),
        ),
    )
    assert sender.calls == [(0x4301, None)]


def test_start_firmware_upgrade() -> None:
    service, sender = _service()
    service.start_firmware_upgrade()
    assert sender.calls == [(0x4205, None)]


def test_upgrade_progress_and_sync() -> None:
    service, _ = _service(
        {
            0x401E: {
                "status": "downloading",
                "download_progress": 40,
                "upgrade_time": 180,
                "reboot_time": 90,
            },
            0x4235: {"status": "sync", "failed_device_id_list": ["BBBB"]},
        }
    )
    assert service.get_upgrade_progress() == UpgradeProgress(
        status="downloading", download_progress=40, upgrade_time=180, reboot_time=90
    )
    assert service.get_upgrade_sync() == UpgradeSync(status="sync", failed_device_ids=("BBBB",))


def test_auto_update() -> None:
    # The router sends the times as strings.
    service, sender = _service(
        {0x427E: {"enable_auto_update": True, "time_begin": "120", "time_end": "240"}}
    )
    assert service.get_auto_update() == AutoUpdate(enabled=True, start=120, end=240)
    service.set_auto_update(enabled=False)
    service.set_auto_update(start=60, end=180)
    assert sender.calls[1:] == [
        (0x427F, {"enable_auto_update": False}),
        (0x427F, {"time_begin": 60, "time_end": 180}),
    ]
    with pytest.raises(ValueError, match="Failed to set auto update"):
        service.set_auto_update()
    with pytest.raises(ValueError, match="minutes after midnight"):
        service.set_auto_update(start=1440)


def test_reboot_schedule() -> None:
    service, sender = _service(
        {0x42E0: {"enable": True, "setting": {"mode": "every_week", "time": 240, "day": 5}}}
    )
    assert service.get_reboot_schedule() == RebootSchedule(
        enabled=True, mode="every_week", time=240, day=5
    )
    service.set_reboot_schedule(enabled=False)
    service.set_reboot_schedule(mode="every_day", time=300)
    assert sender.calls[1:] == [
        (0x42E1, {"enable": False}),
        (0x42E1, {"setting": {"mode": "every_day", "time": 300}}),
    ]
    with pytest.raises(ValueError, match="Failed to set reboot schedule"):
        service.set_reboot_schedule()
    with pytest.raises(ValueError, match="mode"):
        service.set_reboot_schedule(mode="hourly")  # type: ignore[arg-type]


def test_reboot_schedule_without_setting() -> None:
    service, _ = _service({0x42E0: {"enable": False}})
    assert service.get_reboot_schedule() == RebootSchedule(enabled=False, mode="", time=0, day=None)
