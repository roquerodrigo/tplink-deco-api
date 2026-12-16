"""Camera security: keep cameras local or offline while someone is home."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_object, get_str, get_str_tuple
from ._utils import normalize_mac


@dataclass(frozen=True)
class CameraSecurity:
    """The local-only and home-mode settings for cameras.

    Home mode cuts the cameras' internet while chosen phones are home
    (``auto_block_enabled``) or on a timer (``timing_block_enabled``).
    """

    local_only_enabled: bool
    local_only_cameras: tuple[str, ...]
    home_mode_status: str
    home_mode_internet_blocked: bool
    home_mode_cameras: tuple[str, ...]
    auto_block_enabled: bool
    timing_block_enabled: bool

    @classmethod
    def from_api(cls, data: JsonObject) -> CameraSecurity:
        """Build ``CameraSecurity`` from a router payload."""
        local = get_object(data, "local_only_mode")
        home = get_object(data, "home_mode")
        return cls(
            local_only_enabled=get_bool(local, "enable"),
            local_only_cameras=_macs(local),
            home_mode_status=get_str(home, "status"),
            home_mode_internet_blocked=get_bool(home, "internet_blocked"),
            home_mode_cameras=_macs(home),
            auto_block_enabled=get_bool(get_object(home, "auto_block"), "enable"),
            timing_block_enabled=get_bool(get_object(home, "timing_block"), "enable"),
        )


def _macs(data: JsonObject) -> tuple[str, ...]:
    return tuple(normalize_mac(mac) for mac in get_str_tuple(data, "camera_list"))
