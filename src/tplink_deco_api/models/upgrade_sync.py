"""Whether every unit of the mesh runs the same firmware."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_str, get_str_tuple


@dataclass(frozen=True)
class UpgradeSync:
    """Firmware sync ``status`` across the mesh and the units that failed to update."""

    status: str
    failed_device_ids: tuple[str, ...]

    @classmethod
    def from_api(cls, data: JsonObject) -> UpgradeSync:
        """Build ``UpgradeSync`` from a router payload."""
        return cls(
            status=get_str(data, "status"),
            failed_device_ids=get_str_tuple(data, "failed_device_id_list"),
        )
