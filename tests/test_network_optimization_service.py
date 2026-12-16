"""Unit tests for ``NetworkOptimizationService``."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tplink_deco_api import (
    AntiInterferenceBand,
    AntiInterferenceSummary,
    ChannelAvailability,
    ChannelOptimizationEvent,
    ChannelSample,
    ChannelScore,
    NetworkOptimizationService,
    NetworkOptimizationStatus,
    NetworkQuality,
    NetworkScan,
    OptimizationItem,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from tplink_deco_api._json import JsonValue


class _RecordingSender:
    def __init__(self, result: JsonValue = None) -> None:
        self.calls: list[tuple[int, Mapping[str, JsonValue] | None]] = []
        self._result = result

    def __call__(self, opcode: int, params: Mapping[str, JsonValue] | None = None) -> JsonValue:
        self.calls.append((opcode, params))
        return self._result


def _service(result: JsonValue = None) -> tuple[NetworkOptimizationService, _RecordingSender]:
    sender = _RecordingSender(result)
    return NetworkOptimizationService(sender), sender


def test_scan() -> None:
    service, sender = _service(
        {
            "need_optimize": True,
            "optimize_item": {"channel": True},
            "optimize_time": 1700000000,
            "scan_time": 1700000100,
        }
    )
    assert service.scan() == NetworkScan(
        need_optimize=True,
        channel_needs_optimize=True,
        scan_time=1700000100,
        optimize_time=1700000000,
    )
    assert sender.calls == [(0x424F, None)]


def test_optimize() -> None:
    service, sender = _service(result=True)
    service.optimize()
    assert sender.calls == [(0x4250, None)]


def test_get_status() -> None:
    service, sender = _service(
        {
            "status": "scanning",
            "need_optimize": False,
            "scan_time": 5,
            "optimize_time": 4,
            "optimize_item": {
                "channel": {"need_optimize": True, "optimize_time": 3},
                "topology": {"need_optimize": False, "optimize_time": 2},
            },
        }
    )
    assert service.get_status() == NetworkOptimizationStatus(
        status="scanning",
        need_optimize=False,
        scan_time=5,
        optimize_time=4,
        channel=OptimizationItem(need_optimize=True, optimize_time=3),
        topology=OptimizationItem(need_optimize=False, optimize_time=2),
    )
    assert sender.calls == [(0x4295, None)]


def test_get_status_tolerates_missing_items() -> None:
    service, _ = _service({"status": "idle"})
    status = service.get_status()
    assert status.channel is None
    assert status.topology is None
    assert status.is_scanning is False


def test_get_status_tolerates_non_object_result() -> None:
    service, _ = _service(None)
    assert service.get_status().status == ""


@pytest.mark.parametrize("operation", ["scan", "optimize", "scanAndOptimize"])
def test_start_anti_interference(operation: str) -> None:
    service, sender = _service(result=True)
    service.start_anti_interference(operation)  # type: ignore[arg-type]
    assert sender.calls == [(0x4422, {"operationType": operation})]


def test_start_anti_interference_rejects_unknown_operation() -> None:
    service, sender = _service(result=True)
    with pytest.raises(ValueError, match="operation"):
        service.start_anti_interference("nuke")  # type: ignore[arg-type]
    assert sender.calls == []


def test_get_anti_interference_summary() -> None:
    service, sender = _service(
        {
            "enableAutoOptimize": True,
            "enablePeriodScan": False,
            "enableFixChannel": False,
            "interferenceList": [1, 0, 2],
            "state": "idle",
            "timeZone": "UTC+01:00",
            "optimizeList": [
                {
                    "band": "band5_1",
                    "events": [
                        {
                            "timestamp": 1700000000,
                            "action": 1,
                            "oldChannel": 36,
                            "newChannel": 48,
                            "newChannelBandwidth": 80,
                            "channelUtilization": 40,
                            "interference": 3,
                            "coChannel": 2,
                            "adjacent": 1,
                            "channelScoreList": [{"channel": 36, "score": 50}],
                        }
                    ],
                },
                "garbage",
            ],
        }
    )
    summary = service.get_anti_interference_summary()
    assert summary == AntiInterferenceSummary(
        state="idle",
        time_zone="UTC+01:00",
        auto_optimize=True,
        period_scan=False,
        fixed_channel=False,
        interference=(1, 0, 2),
        bands=(
            AntiInterferenceBand(
                band="band5_1",
                events=(
                    ChannelOptimizationEvent(
                        timestamp=1700000000,
                        action=1,
                        old_channel=36,
                        new_channel=48,
                        new_channel_bandwidth=80,
                        channel_utilization=40,
                        interference=3,
                        co_channel=2,
                        adjacent=1,
                        channel_scores=(ChannelScore(channel=36, score=50),),
                    ),
                ),
            ),
        ),
    )
    assert sender.calls == [(0x4423, {"date": "today"})]


def test_get_anti_interference_summary_yesterday() -> None:
    service, sender = _service({})
    service.get_anti_interference_summary("yesterday")
    assert sender.calls == [(0x4423, {"date": "yesterday"})]


def test_date_is_validated() -> None:
    service, sender = _service({})
    with pytest.raises(ValueError, match="date"):
        service.get_channel_availability("tomorrow")  # type: ignore[arg-type]
    assert sender.calls == []


def test_get_channel_availability() -> None:
    sample = {
        "timestamp": 1700000000,
        "channel": 6,
        "channelWidth": 20,
        "channelUtilization": 55,
        "nwifi": 12,
        "obss": 30,
        "optimizeEvent": 0,
        "bandEnable": 1,
    }
    service, sender = _service(
        {"timeZone": "UTC", "channelAvailability24G": [sample], "channelAvailability5G": []}
    )
    assert service.get_channel_availability() == ChannelAvailability(
        time_zone="UTC",
        band_2g=(
            ChannelSample(
                timestamp=1700000000,
                channel=6,
                channel_width=20,
                channel_utilization=55,
                neighbor_networks=12,
                obss=30,
                optimize_event=0,
                band_enabled=True,
            ),
        ),
        band_5g=(),
        band_6g=(),
    )
    assert sender.calls == [(0x4424, {"date": "today"})]


def test_set_auto_optimize_sends_only_given_flags() -> None:
    service, sender = _service(result=True)
    service.set_auto_optimize(auto_optimize=True)
    service.set_auto_optimize(auto_optimize=False, period_scan=True)
    assert sender.calls == [
        (0x4421, {"enableAutoOptimize": True}),
        (0x4421, {"enableAutoOptimize": False, "enablePeriodScan": True}),
    ]


def test_set_auto_optimize_requires_a_flag() -> None:
    service, sender = _service(result=True)
    with pytest.raises(ValueError, match="auto_optimize"):
        service.set_auto_optimize()
    assert sender.calls == []


_QUALITY_PARAMS = {"scan_type": ["network_quality"]}


def test_start_quality_scan() -> None:
    service, sender = _service(result=True)
    service.start_quality_scan()
    assert sender.calls == [(0x4263, _QUALITY_PARAMS)]


def test_stop_quality_scan() -> None:
    service, sender = _service(result=True)
    service.stop_quality_scan()
    assert sender.calls == [(0x4264, _QUALITY_PARAMS)]


def test_optimize_channels() -> None:
    service, sender = _service(result=True)
    service.optimize_channels()
    assert sender.calls == [(0x4266, None)]


def test_get_network_quality_as_the_x20_reports_it() -> None:
    # Captured from an X20 v3.0 on firmware 1.4.0 in access-point mode.
    service, sender = _service(
        {
            "network_quality": {
                "state": "idle",
                "detail": [{"state": "optimal", "type": "channel_quality"}],
            }
        }
    )
    quality = service.get_network_quality()
    assert quality == NetworkQuality(state="idle", checks={"channel_quality": "optimal"})
    assert quality.channel_quality == "optimal"
    assert not quality.is_scanning
    assert not quality.can_optimize
    assert sender.calls == [(0x4265, _QUALITY_PARAMS)]


def test_network_quality_optimizable_while_idle() -> None:
    service, _ = _service(
        {
            "network_quality": {
                "state": "idle",
                "detail": [
                    {"state": "optimizable", "type": "channel_quality"},
                    {"state": "optimal", "type": "other_check"},
                ],
            }
        }
    )
    quality = service.get_network_quality()
    assert quality.can_optimize
    assert quality.checks == {"channel_quality": "optimizable", "other_check": "optimal"}


def test_network_quality_scanning_without_details() -> None:
    service, _ = _service({"network_quality": {"state": "scanning"}})
    quality = service.get_network_quality()
    assert quality.is_scanning
    assert quality.channel_quality is None
    assert not quality.can_optimize


def test_network_quality_with_an_empty_result() -> None:
    service, _ = _service(None)
    assert service.get_network_quality() == NetworkQuality(state="", checks={})


def test_network_quality_skips_malformed_details() -> None:
    service, _ = _service(
        {"network_quality": {"state": "idle", "detail": ["junk", {"state": "optimal"}]}}
    )
    assert service.get_network_quality().checks == {}


@pytest.mark.parametrize(
    ("state", "check", "scanning"),
    [
        ("scanning", "optimal", True),
        ("waiting", "optimal", True),
        ("idle", "checking", True),
        ("idle", "waiting", True),
        ("idle", "optimizable", False),
        ("abort", "abort", False),
    ],
)
def test_network_quality_is_scanning_until_every_check_ends(
    state: str, check: str, *, scanning: bool
) -> None:
    quality = NetworkQuality(state=state, checks={"channel_quality": check})
    assert quality.is_scanning is scanning
