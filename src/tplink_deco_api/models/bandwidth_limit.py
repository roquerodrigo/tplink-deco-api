"""Internet bandwidth the QoS engine works with."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int


@dataclass(frozen=True)
class BandwidthLimit:
    """Declared down/up bandwidth of the internet line, in the router's units.

    ``configured`` says whether it was ever set; ``*_max`` are the highest
    values the router accepts.
    """

    enabled: bool
    configured: bool
    downstream: int
    upstream: int
    downstream_max: int
    upstream_max: int

    @classmethod
    def from_api(cls, data: JsonObject) -> BandwidthLimit:
        """Build ``BandwidthLimit`` from a router payload."""
        return cls(
            enabled=get_bool(data, "enable"),
            configured=get_bool(data, "has_set_bandwidth"),
            downstream=get_int(data, "downstream_bandwidth"),
            upstream=get_int(data, "upstream_bandwidth"),
            downstream_max=get_int(data, "downstream_bandwidth_max"),
            upstream_max=get_int(data, "upstream_bandwidth_max"),
        )
