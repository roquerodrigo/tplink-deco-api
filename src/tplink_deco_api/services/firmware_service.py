"""Firmware updates and scheduled maintenance, which the app handles over TMP."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from ..models.auto_update import AutoUpdate
from ..models.firmware_update import FirmwareUpdate
from ..models.reboot_schedule import RebootSchedule
from ..models.upgrade_progress import UpgradeProgress
from ..models.upgrade_sync import UpgradeSync
from ._tmp import as_object, as_objects, present, require_choice, require_fields, require_minute

if TYPE_CHECKING:
    from .._json import JsonValue
    from ._tmp import TmpRequestSender

type RebootMode = Literal["every_day", "every_week"]

OPCODE_UPGRADE_PROGRESS = 0x401E
OPCODE_UPGRADE_START = 0x4205
OPCODE_UPGRADE_SYNC = 0x4235
OPCODE_AUTO_UPDATE_GET = 0x427E
OPCODE_AUTO_UPDATE_SET = 0x427F
OPCODE_REBOOT_SCHEDULE_GET = 0x42E0
OPCODE_REBOOT_SCHEDULE_SET = 0x42E1
OPCODE_FIRMWARE_LIST = 0x4301

_REBOOT_MODES: frozenset[str] = frozenset({"every_day", "every_week"})


class FirmwareService:
    """Check for and install firmware, and schedule updates and reboots.

    Times are minutes after midnight. Setters send only the fields given.
    """

    def __init__(self, send: TmpRequestSender) -> None:
        self._send = send

    def get_firmware_updates(self) -> tuple[FirmwareUpdate, ...]:
        """Return the latest firmware for each model of the mesh."""
        result = as_object(self._send(OPCODE_FIRMWARE_LIST, None))
        return tuple(FirmwareUpdate.from_api(item) for item in as_objects(result.get("fw_list")))

    def start_firmware_upgrade(self) -> None:
        """Download and install the pending firmware on every unit that needs it.

        The units reboot; follow it with :meth:`get_upgrade_progress`.
        """
        self._send(OPCODE_UPGRADE_START, None)

    def get_upgrade_progress(self) -> UpgradeProgress:
        """Return how far a firmware upgrade has got."""
        return UpgradeProgress.from_api(as_object(self._send(OPCODE_UPGRADE_PROGRESS, None)))

    def get_upgrade_sync(self) -> UpgradeSync:
        """Return whether every unit runs the same firmware after an upgrade."""
        return UpgradeSync.from_api(as_object(self._send(OPCODE_UPGRADE_SYNC, None)))

    def get_auto_update(self) -> AutoUpdate:
        """Return the automatic-update switch and window."""
        return AutoUpdate.from_api(as_object(self._send(OPCODE_AUTO_UPDATE_GET, None)))

    def set_auto_update(
        self, *, enabled: bool | None = None, start: int | None = None, end: int | None = None
    ) -> None:
        """Turn automatic updates on or off and/or change their window."""
        action = "set auto update"
        require_minute(start, action)
        require_minute(end, action)
        params = present(enable_auto_update=enabled, time_begin=start, time_end=end)
        require_fields(params, action)
        self._send(OPCODE_AUTO_UPDATE_SET, params)

    def get_reboot_schedule(self) -> RebootSchedule:
        """Return when the mesh reboots by itself."""
        return RebootSchedule.from_api(as_object(self._send(OPCODE_REBOOT_SCHEDULE_GET, None)))

    def set_reboot_schedule(
        self,
        *,
        enabled: bool | None = None,
        mode: RebootMode | None = None,
        time: int | None = None,
        day: int | None = None,
    ) -> None:
        """Turn the scheduled reboot on or off and/or change when it happens."""
        action = "set reboot schedule"
        if mode is not None:
            require_choice(mode, _REBOOT_MODES, action, "mode")
        require_minute(time, action)
        setting = present(mode=mode, time=time, day=day)
        params: dict[str, JsonValue] = present(enable=enabled)
        if setting:
            params["setting"] = setting
        require_fields(params, action)
        self._send(OPCODE_REBOOT_SCHEDULE_SET, params)
