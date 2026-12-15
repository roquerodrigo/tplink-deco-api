"""QoS mode, priorities and line bandwidth, set by the app over TMP."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from ..models.bandwidth_limit import BandwidthLimit
from ..models.qos_settings import QosSettings
from ._tmp import as_object, present, require_choice, require_fields

if TYPE_CHECKING:
    from collections.abc import Mapping

    from .._json import JsonValue
    from ._tmp import TmpRequestSender

type QosMode = Literal[
    "fair",
    "game",
    "media",
    "surf",
    "chat",
    "streaming_media",
    "online_conference",
    "social",
    "custom",
]
type QosPriority = Literal["restrictive", "normal", "prior"]

OPCODE_QOS_GET = 0x4036
OPCODE_QOS_SET = 0x4037
OPCODE_BANDWIDTH_GET = 0x4219
OPCODE_BANDWIDTH_SET = 0x421A

_MODES: frozenset[str] = frozenset(
    {
        "fair",
        "game",
        "media",
        "surf",
        "chat",
        "streaming_media",
        "online_conference",
        "social",
        "custom",
    }
)
_PRIORITIES: frozenset[str] = frozenset({"restrictive", "normal", "prior"})


class QosService:
    """Prioritize traffic by kind and declare the line's bandwidth."""

    def __init__(self, send: TmpRequestSender) -> None:
        self._send = send

    def get_qos(self) -> QosSettings:
        """Return the QoS mode and custom priorities."""
        return QosSettings.from_api(as_object(self._send(OPCODE_QOS_GET, None)))

    def set_qos(
        self, *, mode: QosMode | None = None, priorities: Mapping[str, QosPriority] | None = None
    ) -> None:
        """Choose the QoS mode and/or the per-category priorities of ``custom`` mode."""
        action = "set QoS"
        if mode is not None:
            require_choice(mode, _MODES, action, "mode")
        params: dict[str, JsonValue] = present(qos_mode=mode)
        if priorities:
            for priority in priorities.values():
                require_choice(priority, _PRIORITIES, action, "priority")
            params["custom_detail"] = dict(priorities)
        require_fields(params, action)
        self._send(OPCODE_QOS_SET, params)

    def get_bandwidth(self) -> BandwidthLimit:
        """Return the line bandwidth QoS works with."""
        return BandwidthLimit.from_api(as_object(self._send(OPCODE_BANDWIDTH_GET, None)))

    def set_bandwidth(
        self,
        *,
        enabled: bool | None = None,
        downstream: int | None = None,
        upstream: int | None = None,
    ) -> None:
        """Turn the bandwidth setting on or off and/or declare the line's speeds."""
        params = present(
            enable=enabled, downstream_bandwidth=downstream, upstream_bandwidth=upstream
        )
        require_fields(params, "set bandwidth")
        self._send(OPCODE_BANDWIDTH_SET, params)
