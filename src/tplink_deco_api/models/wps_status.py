"""WPS state of the whole mesh."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_int
from .anti_interference import objects as as_objects
from .wps_node import WpsNode

_IDLE = "idle"


@dataclass(frozen=True)
class WpsStatus:
    """WPS on every unit, and how long a WPS window lasts in seconds."""

    scanning_time: int
    nodes: tuple[WpsNode, ...]

    @property
    def is_scanning(self) -> bool:
        """Whether any unit is waiting for a device to press its WPS button."""
        return any(node.state not in {"", _IDLE} for node in self.nodes)

    @classmethod
    def from_api(cls, data: JsonObject) -> WpsStatus:
        """Build ``WpsStatus`` from a router payload."""
        return cls(
            scanning_time=get_int(data, "scanning_time"),
            nodes=tuple(WpsNode.from_api(item) for item in as_objects(data.get("wps_list"))),
        )
