"""Channel and channel width of one Wi-Fi band."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int
from .anti_interference import objects as as_objects


@dataclass(frozen=True)
class BandChannelWidth:
    """Channel set-up of one band (``band2_4``, ``band5``, ``band5_2``, ``band6``, …).

    ``bandwidth`` is the width in use in MHz and ``configured_bandwidth`` the
    one chosen; ``auto_bandwidth`` and ``auto_channel`` say whether the router
    picks them. ``supported_bandwidths`` lists the widths the band offers,
    empty when the router does not say.
    """

    band: str
    bandwidth: int
    configured_bandwidth: int
    auto_bandwidth: bool
    auto_switch: bool
    channel: int
    auto_channel: bool
    supported_bandwidths: tuple[int, ...]

    @classmethod
    def from_api(cls, band: str, data: JsonObject) -> BandChannelWidth:
        """Build ``BandChannelWidth`` for ``band`` from a router payload."""
        return cls(
            band=band,
            bandwidth=get_int(data, "bandwidth"),
            configured_bandwidth=get_int(data, "configured_bandwidth"),
            auto_bandwidth=get_bool(data, "auto_bandwidth"),
            auto_switch=get_bool(data, "auto_switch"),
            channel=get_int(data, "channel"),
            auto_channel=get_bool(data, "auto_channel"),
            supported_bandwidths=tuple(
                get_int(item, "bandwidth") for item in as_objects(data.get("support_bandwidth"))
            ),
        )
