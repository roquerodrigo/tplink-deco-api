"""Unit tests for ``HomeShieldService`` (TMP parental control and antivirus)."""

from __future__ import annotations

import pytest

from tests._recording_sender import RecordingSender
from tplink_deco_api import (
    AntivirusAllowList,
    FamilyTime,
    HomeShieldService,
    HomeShieldSubscription,
    ParentalProfile,
    ParentalProfiles,
    ProtectionSettings,
)


def _service(results: dict[int, object] | None = None) -> tuple[HomeShieldService, RecordingSender]:
    sender = RecordingSender(results, default=True)  # type: ignore[arg-type]
    return HomeShieldService(sender), sender


_PROFILE = {
    "owner_id": "1",
    "name": "S2lkcw==",
    "client_list": ["AA-BB-CC-DD-EE-FF", 3],
    "internet_blocked": True,
    "available": True,
    "today_online_time": 35,
    "today_allow_max_time": 120,
    "block_duration": 30,
    "website_list": ["example.com"],
}


def test_get_profiles() -> None:
    service, sender = _service(
        {
            0x4270: {
                "support_adjust_time": True,
                "owner_list": [_PROFILE, "junk"],
                "owner_max_count": 16,
                "client_owner_max_count": 32,
            }
        }
    )
    assert service.get_profiles() == ParentalProfiles(
        profiles=(
            ParentalProfile(
                owner_id="1",
                name="Kids",
                client_macs=("AA:BB:CC:DD:EE:FF",),
                internet_blocked=True,
                available=True,
                today_online_minutes=35,
                today_allowed_minutes=120,
                block_duration=30,
            ),
        ),
        max_profiles=16,
        max_clients_per_profile=32,
    )
    assert sender.calls == [(0x4270, None)]


def test_get_profiles_empty_as_on_the_x20() -> None:
    service, _ = _service(
        {0x4270: {"owner_list": [], "owner_max_count": 16, "client_owner_max_count": 32}}
    )
    assert service.get_profiles().profiles == ()


def test_pause_and_bonus() -> None:
    service, sender = _service()
    service.set_profile_internet_blocked("1", blocked=True)
    service.add_bonus_time("1", minutes=30)
    assert sender.calls == [
        (0x4273, {"owner_id": "1", "internet_blocked": True}),
        (0x4274, {"owner_id": "1", "time": 30, "bypass_time": 30}),
    ]
    with pytest.raises(ValueError, match="positive"):
        service.add_bonus_time("1", minutes=0)


def test_family_time() -> None:
    # The router sends "enable" as a string on an X20 v3.0.
    service, sender = _service(
        {
            0x4278: {
                "end_timestamp": 0,
                "time": 0,
                "client_list": [],
                "enable": "false",
                "remaining_time": 0,
            }
        }
    )
    assert service.get_family_time() == FamilyTime(
        enabled=False, minutes=0, client_macs=(), end_timestamp=0, remaining_minutes=0
    )
    service.start_family_time(minutes=60, client_macs=["aa:bb:cc:dd:ee:ff"])
    service.stop_family_time()
    assert sender.calls[1:] == [
        (0x4279, {"enable": True, "time": 60, "client_list": ["AA-BB-CC-DD-EE-FF"]}),
        (0x4279, {"enable": False}),
    ]
    with pytest.raises(ValueError, match="positive"):
        service.start_family_time(minutes=0, client_macs=[])


def test_subscription() -> None:
    service, _ = _service(
        {0x424E: {"expired_timestamp": 1909152000, "is_expired": False, "has_pay_firmware": False}}
    )
    assert service.get_subscription() == HomeShieldSubscription(
        expires=1909152000, expired=False, paid_firmware=False
    )


def test_antivirus_switch_and_protections() -> None:
    service, sender = _service(
        {
            0x4261: {"enable": False},
            0x4267: {"iot_protection": True, "intrusion_prevention": False, "web_protection": True},
        }
    )
    assert service.get_antivirus() is False
    assert service.get_protection() == ProtectionSettings(
        web_protection=True, iot_protection=True, intrusion_prevention=False
    )
    service.set_antivirus(enabled=True)
    service.set_protection(intrusion_prevention=True)
    assert sender.calls[2:] == [
        (0x4262, {"enable": True}),
        (0x4268, {"intrusion_prevention": True}),
    ]
    with pytest.raises(ValueError, match="Failed to set protection"):
        service.set_protection()


def test_antivirus_allow_lists() -> None:
    service, _ = _service(
        {
            0x437B: {
                "white_list": {
                    "iot_protection": [
                        {"mac": "AA-BB-CC-DD-EE-FF", "name": "Q2Ft", "client_type": "camera"}
                    ],
                    "intrusion_prevention": [],
                    "web_protection": [],
                },
                "web_protection_max_count": 128,
            },
            0x4323: {"website_list": ["example.com", 7], "max_count": 256},
        }
    )
    allow = service.get_antivirus_allow_list()
    assert allow == AntivirusAllowList(
        web_protection=(), iot_protection=("AA:BB:CC:DD:EE:FF",), intrusion_prevention=()
    )
    assert service.get_allowed_websites() == ("example.com",)
