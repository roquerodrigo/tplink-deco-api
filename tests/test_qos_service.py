"""Unit tests for ``QosService`` (TMP QoS and bandwidth)."""

from __future__ import annotations

import pytest

from tests._recording_sender import RecordingSender
from tplink_deco_api import BandwidthLimit, QosService, QosSettings


def _service(results: dict[int, object] | None = None) -> tuple[QosService, RecordingSender]:
    sender = RecordingSender(results, default=True)  # type: ignore[arg-type]
    return QosService(sender), sender


def test_qos() -> None:
    # Shape of an X20 v3.0 (firmware 1.4.0) answer to opcode 0x4036.
    service, sender = _service(
        {
            0x4036: {
                "qos_mode": "fair",
                "custom_detail": {"surf": "normal", "game": "prior", "download": 3},
            }
        }
    )
    assert service.get_qos() == QosSettings(
        mode="fair", priorities={"surf": "normal", "game": "prior"}
    )
    service.set_qos(mode="game")
    service.set_qos(mode="custom", priorities={"game": "prior", "download": "restrictive"})
    assert sender.calls[1:] == [
        (0x4037, {"qos_mode": "game"}),
        (
            0x4037,
            {"qos_mode": "custom", "custom_detail": {"game": "prior", "download": "restrictive"}},
        ),
    ]


def test_set_qos_validates() -> None:
    service, _ = _service()
    with pytest.raises(ValueError, match="Failed to set QoS"):
        service.set_qos()
    with pytest.raises(ValueError, match="mode"):
        service.set_qos(mode="turbo")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="priority"):
        service.set_qos(priorities={"game": "max"})  # type: ignore[dict-item]


def test_bandwidth() -> None:
    # Shape of an X20 v3.0 answer to opcode 0x4219.
    service, sender = _service(
        {
            0x4219: {
                "upstream_bandwidth": 100,
                "has_set_bandwidth": False,
                "downstream_bandwidth_max": 1024000,
                "downstream_bandwidth": 200,
                "upstream_bandwidth_max": 1024000,
                "enable": False,
            }
        }
    )
    assert service.get_bandwidth() == BandwidthLimit(
        enabled=False,
        configured=False,
        downstream=200,
        upstream=100,
        downstream_max=1024000,
        upstream_max=1024000,
    )
    service.set_bandwidth(enabled=True, downstream=600, upstream=60)
    assert sender.calls[1] == (
        0x421A,
        {"enable": True, "downstream_bandwidth": 600, "upstream_bandwidth": 60},
    )
    with pytest.raises(ValueError, match="Failed to set bandwidth"):
        service.set_bandwidth()
