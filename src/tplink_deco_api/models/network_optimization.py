"""Results of the Deco app's classic "Network Optimization" (scan, then apply)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int, get_object, get_str

_SCANNING = "scanning"


@dataclass(frozen=True)
class NetworkScan:
    """Outcome of a scan: whether the router found a better channel set-up.

    Times are Unix timestamps in seconds; 0 when the router has none.
    """

    need_optimize: bool
    channel_needs_optimize: bool
    scan_time: int
    optimize_time: int

    @classmethod
    def from_api(cls, data: JsonObject) -> NetworkScan:
        """Build ``NetworkScan`` from a router payload."""
        return cls(
            need_optimize=get_bool(data, "need_optimize"),
            channel_needs_optimize=get_bool(get_object(data, "optimize_item"), "channel"),
            scan_time=get_int(data, "scan_time"),
            optimize_time=get_int(data, "optimize_time"),
        )


@dataclass(frozen=True)
class OptimizationItem:
    """Whether one aspect (channel or topology) needs optimizing, and when it last was."""

    need_optimize: bool
    optimize_time: int

    @classmethod
    def from_api(cls, data: JsonObject) -> OptimizationItem:
        """Build ``OptimizationItem`` from a router payload."""
        return cls(
            need_optimize=get_bool(data, "need_optimize"),
            optimize_time=get_int(data, "optimize_time"),
        )


@dataclass(frozen=True)
class NetworkOptimizationStatus:
    """Current state of the classic network optimization (``idle`` or ``scanning``)."""

    status: str
    need_optimize: bool
    scan_time: int
    optimize_time: int
    channel: OptimizationItem | None
    topology: OptimizationItem | None

    @property
    def is_scanning(self) -> bool:
        """Whether a scan is still running."""
        return self.status == _SCANNING

    @classmethod
    def from_api(cls, data: JsonObject) -> NetworkOptimizationStatus:
        """Build ``NetworkOptimizationStatus`` from a router payload."""
        items = get_object(data, "optimize_item")
        return cls(
            status=get_str(data, "status"),
            need_optimize=get_bool(data, "need_optimize"),
            scan_time=get_int(data, "scan_time"),
            optimize_time=get_int(data, "optimize_time"),
            channel=_item(items, "channel"),
            topology=_item(items, "topology"),
        )


def _item(items: JsonObject, key: str) -> OptimizationItem | None:
    value = items.get(key)
    return OptimizationItem.from_api(value) if isinstance(value, Mapping) else None
