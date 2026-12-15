"""The mesh's Deco units, read over TMP."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..models.device import Device
from ._tmp import as_object, as_objects

if TYPE_CHECKING:
    from ._tmp import TmpRequestSender

OPCODE_DEVICE_LIST = 0x400F


class MeshService:
    """List the Deco units of the mesh.

    Recent firmware answers the web API's ``device_list`` form with an error;
    the app reads the same data over TMP.
    """

    def __init__(self, send: TmpRequestSender) -> None:
        self._send = send

    def get_devices(self) -> tuple[Device, ...]:
        """Return every Deco unit, the main one first as the router lists them."""
        result = as_object(self._send(OPCODE_DEVICE_LIST, None))
        return tuple(Device.from_api(item) for item in as_objects(result.get("device_list")))
