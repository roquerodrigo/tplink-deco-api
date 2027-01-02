"""HomeShield parental control and antivirus, which the app drives over TMP."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .._json import get_bool, get_str_tuple
from ..models.antivirus_allow_list import AntivirusAllowList
from ..models.family_time import FamilyTime
from ..models.homeshield_subscription import HomeShieldSubscription
from ..models.parental_profiles import ParentalProfiles
from ..models.protection_settings import ProtectionSettings
from ._request import require_mac
from ._tmp import as_object, present, require_fields

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ._tmp import TmpRequestSender

OPCODE_SUBSCRIPTION = 0x424E
OPCODE_ANTIVIRUS_GET = 0x4261
OPCODE_ANTIVIRUS_SET = 0x4262
OPCODE_PROTECTION_GET = 0x4267
OPCODE_PROTECTION_SET = 0x4268
OPCODE_PROFILES_GET = 0x4270
OPCODE_PROFILE_MODIFY = 0x4273
OPCODE_PROFILE_BONUS = 0x4274
OPCODE_FAMILY_TIME_GET = 0x4278
OPCODE_FAMILY_TIME_SET = 0x4279
OPCODE_ALLOWED_WEBSITES = 0x4323
OPCODE_ANTIVIRUS_ALLOW_LIST = 0x437B


class HomeShieldService:
    """Parental-control profiles, family time and the antivirus protections.

    This is the Avira-based HomeShield of current firmware.
    """

    def __init__(self, send: TmpRequestSender) -> None:
        self._send = send

    def get_subscription(self) -> HomeShieldSubscription:
        """Return the HomeShield subscription state."""
        return HomeShieldSubscription.from_api(as_object(self._send(OPCODE_SUBSCRIPTION, None)))

    def get_profiles(self) -> ParentalProfiles:
        """Return the parental-control profiles."""
        return ParentalProfiles.from_api(as_object(self._send(OPCODE_PROFILES_GET, None)))

    def set_profile_internet_blocked(self, owner_id: str, *, blocked: bool) -> None:
        """Pause or resume the internet for every client of a profile."""
        self._send(OPCODE_PROFILE_MODIFY, {"owner_id": owner_id, "internet_blocked": blocked})

    def add_bonus_time(self, owner_id: str, *, minutes: int) -> None:
        """Give a profile extra online time today."""
        _require_positive(minutes, "add bonus time")
        self._send(
            OPCODE_PROFILE_BONUS, {"owner_id": owner_id, "time": minutes, "bypass_time": minutes}
        )

    def get_family_time(self) -> FamilyTime:
        """Return whether family time is running."""
        return FamilyTime.from_api(as_object(self._send(OPCODE_FAMILY_TIME_GET, None)))

    def start_family_time(self, *, minutes: int, client_macs: Sequence[str]) -> None:
        """Pause the internet of ``client_macs`` for ``minutes``."""
        _require_positive(minutes, "start family time")
        macs = [require_mac(mac) for mac in client_macs]
        self._send(OPCODE_FAMILY_TIME_SET, {"enable": True, "time": minutes, "client_list": macs})

    def stop_family_time(self) -> None:
        """End family time early."""
        self._send(OPCODE_FAMILY_TIME_SET, {"enable": False})

    def get_antivirus(self) -> bool:
        """Return whether the antivirus is on."""
        return get_bool(as_object(self._send(OPCODE_ANTIVIRUS_GET, None)), "enable")

    def set_antivirus(self, *, enabled: bool) -> None:
        """Turn the antivirus on or off."""
        self._send(OPCODE_ANTIVIRUS_SET, {"enable": enabled})

    def get_protection(self) -> ProtectionSettings:
        """Return which antivirus protections are on."""
        return ProtectionSettings.from_api(as_object(self._send(OPCODE_PROTECTION_GET, None)))

    def set_protection(
        self,
        *,
        web_protection: bool | None = None,
        iot_protection: bool | None = None,
        intrusion_prevention: bool | None = None,
    ) -> None:
        """Turn individual antivirus protections on or off."""
        params = present(
            web_protection=web_protection,
            iot_protection=iot_protection,
            intrusion_prevention=intrusion_prevention,
        )
        require_fields(params, "set protection")
        self._send(OPCODE_PROTECTION_SET, params)

    def get_antivirus_allow_list(self) -> AntivirusAllowList:
        """Return the clients each protection leaves alone."""
        return AntivirusAllowList.from_api(as_object(self._send(OPCODE_ANTIVIRUS_ALLOW_LIST, None)))

    def get_allowed_websites(self) -> tuple[str, ...]:
        """Return the websites web protection never blocks."""
        return get_str_tuple(as_object(self._send(OPCODE_ALLOWED_WEBSITES, None)), "website_list")


def _require_positive(minutes: int, action: str) -> None:
    if minutes <= 0:
        message = f"Failed to {action}: minutes must be positive, got {minutes}"
        raise ValueError(message)
