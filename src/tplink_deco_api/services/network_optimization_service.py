"""Channel optimization the Deco app runs over TMP.

Three generations exist; a router implements one or more of them.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Literal

from ..models.anti_interference import AntiInterferenceSummary
from ..models.channel_availability import ChannelAvailability
from ..models.network_optimization import NetworkOptimizationStatus, NetworkScan
from ..models.network_quality import NetworkQuality

if TYPE_CHECKING:
    from collections.abc import Callable

    from .._json import JsonObject, JsonValue

type TmpRequestSender = Callable[[int, Mapping[str, JsonValue] | None], JsonValue]
type AntiInterferenceOperation = Literal["scan", "optimize", "scanAndOptimize"]
type SummaryDate = Literal["today", "yesterday"]

OPCODE_NETWORK_SCAN = 0x424F
OPCODE_NETWORK_OPTIMIZE = 0x4250
OPCODE_NETWORK_OPTIMIZE_INFO = 0x4295
OPCODE_ANTI_INTERFERENCE_AUTO_SET = 0x4421
OPCODE_ANTI_INTERFERENCE_START = 0x4422
OPCODE_ANTI_INTERFERENCE_SUMMARY = 0x4423
OPCODE_ANTI_INTERFERENCE_CHANNELS = 0x4424
OPCODE_QUALITY_SCAN_START = 0x4263
OPCODE_QUALITY_SCAN_STOP = 0x4264
OPCODE_QUALITY_SCAN_RESULT = 0x4265
OPCODE_QUALITY_OPTIMIZE = 0x4266

_NETWORK_QUALITY = "network_quality"

_OPERATIONS: frozenset[str] = frozenset({"scan", "optimize", "scanAndOptimize"})
_DATES: frozenset[str] = frozenset({"today", "yesterday"})


class NetworkOptimizationService:
    """Scan the air and move the mesh to better channels.

    Routers expose one or more generations:

    * the network-quality scan (``start_quality_scan`` / ``get_network_quality``
      / ``stop_quality_scan`` / ``optimize_channels``), which the app shows when
      the cloud lists ``avira_scan``; X20 and similar answer it even though
      their TMP negotiation does not announce it;
    * ``network_optimization`` (``scan`` / ``optimize`` / ``get_status``);
    * ``anti_interference`` (the ``*_anti_interference`` methods, plus
      ``get_channel_availability`` and ``set_auto_optimize``).

    A router without a generation answers its opcodes with ``business error 12``.
    """

    def __init__(self, send: TmpRequestSender) -> None:
        self._send = send

    def start_quality_scan(self) -> None:
        """Start a network-quality scan; poll ``get_network_quality`` until it ends."""
        self._send(OPCODE_QUALITY_SCAN_START, _quality_params())

    def stop_quality_scan(self) -> None:
        """Abort a running network-quality scan."""
        self._send(OPCODE_QUALITY_SCAN_STOP, _quality_params())

    def get_network_quality(self) -> NetworkQuality:
        """Return whether a quality scan is running and what the last one found."""
        result = _object(self._send(OPCODE_QUALITY_SCAN_RESULT, _quality_params()))
        return NetworkQuality.from_api(_object(result.get(_NETWORK_QUALITY)))

    def optimize_channels(self) -> None:
        """Move the mesh to the channels the last quality scan recommended.

        Wi-Fi clients may drop for a few seconds while the radios move.
        """
        self._send(OPCODE_QUALITY_OPTIMIZE, None)

    def scan(self) -> NetworkScan:
        """Scan the surrounding networks and report whether optimizing would help."""
        return NetworkScan.from_api(_object(self._send(OPCODE_NETWORK_SCAN, None)))

    def optimize(self) -> None:
        """Apply the channel set-up the last scan recommended.

        Wi-Fi clients may drop for a few seconds while the radios move.
        """
        self._send(OPCODE_NETWORK_OPTIMIZE, None)

    def get_status(self) -> NetworkOptimizationStatus:
        """Return whether a scan is running and what the last one found."""
        result = self._send(OPCODE_NETWORK_OPTIMIZE_INFO, None)
        return NetworkOptimizationStatus.from_api(_object(result))

    def start_anti_interference(self, operation: AntiInterferenceOperation) -> None:
        """Start an AI scan, an optimization, or both (``"scanAndOptimize"``)."""
        if operation not in _OPERATIONS:
            message = f"Failed to start anti-interference: unknown operation {operation!r}"
            raise ValueError(message)
        self._send(OPCODE_ANTI_INTERFERENCE_START, {"operationType": operation})

    def get_anti_interference_summary(self, date: SummaryDate = "today") -> AntiInterferenceSummary:
        """Return the settings, state and channel changes of ``date``."""
        result = self._send(OPCODE_ANTI_INTERFERENCE_SUMMARY, {"date": _require_date(date)})
        return AntiInterferenceSummary.from_api(_object(result))

    def get_channel_availability(self, date: SummaryDate = "today") -> ChannelAvailability:
        """Return the channel measurements the router took on ``date``."""
        result = self._send(OPCODE_ANTI_INTERFERENCE_CHANNELS, {"date": _require_date(date)})
        return ChannelAvailability.from_api(_object(result))

    def set_auto_optimize(
        self, *, auto_optimize: bool | None = None, period_scan: bool | None = None
    ) -> None:
        """Turn automatic optimization and periodic scanning on or off.

        Only the flags that are not ``None`` are sent.
        """
        params: dict[str, JsonValue] = {}
        if auto_optimize is not None:
            params["enableAutoOptimize"] = auto_optimize
        if period_scan is not None:
            params["enablePeriodScan"] = period_scan
        if not params:
            message = "Failed to set auto optimize: pass auto_optimize or period_scan"
            raise ValueError(message)
        self._send(OPCODE_ANTI_INTERFERENCE_AUTO_SET, params)


def _require_date(date: str) -> str:
    if date not in _DATES:
        message = f"Failed to read anti-interference data: date must be one of {sorted(_DATES)}"
        raise ValueError(message)
    return date


def _quality_params() -> dict[str, JsonValue]:
    return {"scan_type": [_NETWORK_QUALITY]}


def _object(value: JsonValue | None) -> JsonObject:
    return value if isinstance(value, Mapping) else {}
