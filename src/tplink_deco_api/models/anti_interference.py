"""Results of the Deco app's AI "anti-interference" channel optimization."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .._json import JsonObject, get_bool, get_int, get_str

if TYPE_CHECKING:
    from .._json import JsonValue


@dataclass(frozen=True)
class ChannelScore:
    """Score the router gave a candidate channel when it chose a new one."""

    channel: int
    score: int

    @classmethod
    def from_api(cls, data: JsonObject) -> ChannelScore:
        """Build ``ChannelScore`` from a router payload."""
        return cls(channel=get_int(data, "channel"), score=get_int(data, "score"))


@dataclass(frozen=True)
class ChannelOptimizationEvent:
    """One channel change (or decision not to change) on a band.

    ``timestamp`` is a Unix time in seconds; the other figures are the
    router's own measurements at that moment.
    """

    timestamp: int
    action: int
    old_channel: int
    new_channel: int
    new_channel_bandwidth: int
    channel_utilization: int
    interference: int
    co_channel: int
    adjacent: int
    channel_scores: tuple[ChannelScore, ...]

    @classmethod
    def from_api(cls, data: JsonObject) -> ChannelOptimizationEvent:
        """Build ``ChannelOptimizationEvent`` from a router payload."""
        return cls(
            timestamp=get_int(data, "timestamp"),
            action=get_int(data, "action"),
            old_channel=get_int(data, "oldChannel"),
            new_channel=get_int(data, "newChannel"),
            new_channel_bandwidth=get_int(data, "newChannelBandwidth"),
            channel_utilization=get_int(data, "channelUtilization"),
            interference=get_int(data, "interference"),
            co_channel=get_int(data, "coChannel"),
            adjacent=get_int(data, "adjacent"),
            channel_scores=tuple(
                ChannelScore.from_api(item) for item in objects(data.get("channelScoreList"))
            ),
        )


@dataclass(frozen=True)
class AntiInterferenceBand:
    """Optimization events of one band (``band2_4``, ``band5_1``, …)."""

    band: str
    events: tuple[ChannelOptimizationEvent, ...]

    @classmethod
    def from_api(cls, data: JsonObject) -> AntiInterferenceBand:
        """Build ``AntiInterferenceBand`` from a router payload."""
        return cls(
            band=get_str(data, "band"),
            events=tuple(
                ChannelOptimizationEvent.from_api(item) for item in objects(data.get("events"))
            ),
        )


@dataclass(frozen=True)
class AntiInterferenceSummary:
    """Day summary of the AI anti-interference feature and its settings."""

    state: str
    time_zone: str
    auto_optimize: bool
    period_scan: bool
    fixed_channel: bool
    interference: tuple[int, ...]
    bands: tuple[AntiInterferenceBand, ...]

    @classmethod
    def from_api(cls, data: JsonObject) -> AntiInterferenceSummary:
        """Build ``AntiInterferenceSummary`` from a router payload."""
        raw_interference = data.get("interferenceList")
        interference = (
            tuple(item for item in raw_interference if isinstance(item, int))
            if isinstance(raw_interference, list)
            else ()
        )
        return cls(
            state=get_str(data, "state"),
            time_zone=get_str(data, "timeZone"),
            auto_optimize=get_bool(data, "enableAutoOptimize"),
            period_scan=get_bool(data, "enablePeriodScan"),
            fixed_channel=get_bool(data, "enableFixChannel"),
            interference=interference,
            bands=tuple(
                AntiInterferenceBand.from_api(item) for item in objects(data.get("optimizeList"))
            ),
        )


def objects(value: JsonValue) -> list[JsonObject]:
    """Return the JSON objects of a list value, dropping anything else."""
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, Mapping)]
