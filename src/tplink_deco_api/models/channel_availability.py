"""Per-channel measurements the Deco records for the AI anti-interference feature."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int, get_str
from .anti_interference import objects


@dataclass(frozen=True)
class ChannelSample:
    """One measurement of the channel a band was using.

    ``neighbor_networks`` is the number of other Wi-Fi networks heard,
    ``channel_utilization`` and ``obss`` (airtime taken by overlapping
    networks) are percentages as the router reports them.
    """

    timestamp: int
    channel: int
    channel_width: int
    channel_utilization: int
    neighbor_networks: int
    obss: int
    optimize_event: int
    band_enabled: bool

    @classmethod
    def from_api(cls, data: JsonObject) -> ChannelSample:
        """Build ``ChannelSample`` from a router payload."""
        return cls(
            timestamp=get_int(data, "timestamp"),
            channel=get_int(data, "channel"),
            channel_width=get_int(data, "channelWidth"),
            channel_utilization=get_int(data, "channelUtilization"),
            neighbor_networks=get_int(data, "nwifi"),
            obss=get_int(data, "obss"),
            optimize_event=get_int(data, "optimizeEvent"),
            band_enabled=get_bool(data, "bandEnable"),
        )


@dataclass(frozen=True)
class ChannelAvailability:
    """Channel samples of one day for the 2.4, 5 and 6 GHz bands."""

    time_zone: str
    band_2g: tuple[ChannelSample, ...]
    band_5g: tuple[ChannelSample, ...]
    band_6g: tuple[ChannelSample, ...]

    @classmethod
    def from_api(cls, data: JsonObject) -> ChannelAvailability:
        """Build ``ChannelAvailability`` from a router payload."""
        return cls(
            time_zone=get_str(data, "timeZone"),
            band_2g=_samples(data, "channelAvailability24G"),
            band_5g=_samples(data, "channelAvailability5G"),
            band_6g=_samples(data, "channelAvailability6G"),
        )


def _samples(data: JsonObject, key: str) -> tuple[ChannelSample, ...]:
    return tuple(ChannelSample.from_api(item) for item in objects(data.get(key)))
