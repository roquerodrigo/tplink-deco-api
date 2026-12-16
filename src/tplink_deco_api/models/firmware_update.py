"""Firmware the router offers for one model of the mesh."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int, get_str, get_str_tuple
from ._utils import decode_b64


@dataclass(frozen=True)
class FirmwareUpdate:
    """Latest firmware for one Deco model and whether its units need it.

    ``device_ids`` lists the units the update applies to.
    """

    device_model: str
    name: str
    version: str
    hw_id: str
    oem_id: str
    need_to_upgrade: bool
    need_force_upgrade: bool
    need_to_download: bool
    release_date: str
    release_note: str
    file_size: int
    device_ids: tuple[str, ...]

    @classmethod
    def from_api(cls, data: JsonObject) -> FirmwareUpdate:
        """Build ``FirmwareUpdate`` from a router payload (text fields are base64)."""
        return cls(
            device_model=get_str(data, "device_model"),
            name=decode_b64(get_str(data, "name")),
            version=decode_b64(get_str(data, "version")),
            hw_id=get_str(data, "hw_id"),
            oem_id=get_str(data, "oem_id"),
            need_to_upgrade=get_bool(data, "need_to_upgrade"),
            need_force_upgrade=get_bool(data, "need_force_upgrade"),
            need_to_download=get_bool(data, "need_to_download"),
            release_date=get_str(data, "release_date"),
            release_note=decode_b64(get_str(data, "release_note")),
            file_size=get_int(data, "file_size"),
            device_ids=get_str_tuple(data, "device_id_list"),
        )
