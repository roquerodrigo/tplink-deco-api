"""Unit tests for ``EcoService`` (LED, eco mode and Wi-Fi schedule over TMP)."""

from __future__ import annotations

import pytest

from tests._recording_sender import RecordingSender
from tplink_deco_api import EcoMode, EcoService, LedSettings, WifiSchedule


def _service(results: dict[int, object] | None = None) -> tuple[EcoService, RecordingSender]:
    sender = RecordingSender(results, default=True)  # type: ignore[arg-type]
    return EcoService(sender), sender


def test_led() -> None:
    service, sender = _service(
        {0x401A: {"enable": True, "enable_night_mode": True, "time_end": 360, "time_begin": 1320}}
    )
    assert service.get_led() == LedSettings(
        enabled=True, night_mode=True, night_start=1320, night_end=360
    )
    service.set_led(enabled=False)
    service.set_led(night_mode=True, night_start=1380, night_end=420)
    assert sender.calls[1:] == [
        (0x401B, {"enable": False}),
        (0x401B, {"enable_night_mode": True, "time_begin": 1380, "time_end": 420}),
    ]
    with pytest.raises(ValueError, match="Failed to set LED"):
        service.set_led()


# Shape of an X20 v3.0 (firmware 1.4.0) answer to opcode 0x43C0.
_ECO = {
    "has_set_eco_mode": True,
    "duration": {
        "eco_mode_duration": 7246,
        "led_control_duration": 2458,
        "wifi_schedule_duration": 0,
    },
    "power_mode": {
        "schedule_mode": "all_day",
        "type": "normal_power",
        "time_end": 420,
        "time_begin": 1320,
    },
    "enable": False,
}


def test_get_eco_mode() -> None:
    service, sender = _service({0x43C0: _ECO})
    assert service.get_eco_mode() == EcoMode(
        enabled=False,
        configured=True,
        power_type="normal_power",
        schedule_mode="all_day",
        start=1320,
        end=420,
        eco_mode_minutes=7246,
        led_control_minutes=2458,
        wifi_schedule_minutes=0,
    )
    assert sender.calls == [(0x43C0, None)]


def test_set_eco_mode() -> None:
    service, sender = _service()
    service.set_eco_mode(enabled=True)
    service.set_eco_mode(power_type="low_power", schedule_mode="custom", start=0, end=360)
    assert sender.calls == [
        (0x43C1, {"enable": True}),
        (
            0x43C1,
            {
                "power_mode": {
                    "type": "low_power",
                    "schedule_mode": "custom",
                    "time_begin": 0,
                    "time_end": 360,
                }
            },
        ),
    ]


def test_set_eco_mode_validates() -> None:
    service, _ = _service()
    with pytest.raises(ValueError, match="Failed to set eco mode"):
        service.set_eco_mode()
    with pytest.raises(ValueError, match="power type"):
        service.set_eco_mode(power_type="turbo")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="schedule mode"):
        service.set_eco_mode(schedule_mode="weekly")  # type: ignore[arg-type]


def test_wifi_schedule() -> None:
    service, sender = _service(
        {
            0x43C2: {
                "has_set_wifi_schedule": True,
                "time_end": 420,
                "enable": False,
                "time_begin": 0,
                "enable_band2_4": False,
            }
        }
    )
    assert service.get_wifi_schedule() == WifiSchedule(
        enabled=False, configured=True, start=0, end=420, include_band2_4=False
    )
    service.set_wifi_schedule(enabled=True, start=60, end=300, include_band2_4=True)
    assert sender.calls[1] == (
        0x43C3,
        {"enable": True, "time_begin": 60, "time_end": 300, "enable_band2_4": True},
    )
    with pytest.raises(ValueError, match="Failed to set Wi-Fi schedule"):
        service.set_wifi_schedule()


@pytest.mark.parametrize("minute", [-1, 1440])
def test_times_are_minutes_of_the_day(minute: int) -> None:
    service, _ = _service()
    with pytest.raises(ValueError, match="minutes after midnight"):
        service.set_led(night_start=minute)
