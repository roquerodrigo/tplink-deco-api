"""The mesh's Deco units, read over TMP."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .._json import get_int
from ..models.device import Device
from ..models.device_speed import DeviceSpeed
from ._tmp import as_object, as_objects

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ._tmp import TmpRequestSender

OPCODE_DEVICE_LIST = 0x400F
OPCODE_REBOOT = 0x4016
OPCODE_DEVICE_SPEEDS = 0x422F


class MeshService:
    """List and reboot the Deco units of the mesh.

    Recent firmware answers the web API's ``device_list`` form with an error;
    the app reads the same data over TMP.
    """

    def __init__(self, send: TmpRequestSender) -> None:
        self._send = send

    def get_devices(self) -> tuple[Device, ...]:
        """Return every Deco unit, the main one first as the router lists them."""
        result = as_object(self._send(OPCODE_DEVICE_LIST, None))
        return tuple(Device.from_api(item) for item in as_objects(result.get("device_list")))

    def reboot(self, device_ids: Sequence[str]) -> int:
        """Reboot the given units (``Device.device_id``); return the seconds it takes.

        Rebooting the main unit takes the whole mesh down for that time.
        """
        if not device_ids:
            message = "Failed to reboot: pass at least one device id"
            raise ValueError(message)
        params = {"device_list": [{"device_id": device_id} for device_id in device_ids]}
        return get_int(as_object(self._send(OPCODE_REBOOT, params)), "reboot_time")

    def get_device_speeds(self, device_ids: Sequence[str]) -> tuple[DeviceSpeed, ...]:
        """Return the current traffic through each of the given units."""
        if not device_ids:
            message = "Failed to read device speeds: pass at least one device id"
            raise ValueError(message)
        params = {"device_list": [{"device_id": device_id} for device_id in device_ids]}
        result = as_object(self._send(OPCODE_DEVICE_SPEEDS, params))
        return tuple(
            DeviceSpeed.from_api(item) for item in as_objects(result.get("device_list_speed"))
        )
