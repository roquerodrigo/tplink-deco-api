"""Progress of a firmware upgrade."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_int, get_str


@dataclass(frozen=True)
class UpgradeProgress:
    """Upgrade ``status`` (``idle``, ``downloading``, …), download percent and times in seconds."""

    status: str
    download_progress: int
    upgrade_time: int
    reboot_time: int

    @classmethod
    def from_api(cls, data: JsonObject) -> UpgradeProgress:
        """Build ``UpgradeProgress`` from a router payload."""
        return cls(
            status=get_str(data, "status"),
            download_progress=get_int(data, "download_progress"),
            upgrade_time=get_int(data, "upgrade_time"),
            reboot_time=get_int(data, "reboot_time"),
        )
