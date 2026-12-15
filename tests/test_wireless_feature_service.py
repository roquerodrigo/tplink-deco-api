"""Unit tests for ``WirelessFeatureService`` (TMP radio settings)."""

from __future__ import annotations

import pytest

from tests._recording_sender import RecordingSender
from tplink_deco_api import (
    BandChannelWidth,
    DedicatedBackhaul,
    IotNetwork,
    OfdmaSettings,
    WirelessFeatureService,
    WpsNode,
    WpsStatus,
)


def _service(
    results: dict[int, object] | None = None,
) -> tuple[WirelessFeatureService, RecordingSender]:
    sender = RecordingSender(results, default=True)  # type: ignore[arg-type]
    return WirelessFeatureService(sender), sender


@pytest.mark.parametrize(
    ("getter", "setter", "get_opcode", "set_opcode"),
    [
        ("get_beamforming", "set_beamforming", 0x421B, 0x421C),
        ("get_client_isolation", "set_client_isolation", 0x4302, 0x4303),
        ("get_channel_limits", "set_channel_limits", 0x4390, 0x4391),
    ],
)
def test_switches(getter: str, setter: str, get_opcode: int, set_opcode: int) -> None:
    service, sender = _service({get_opcode: {"enable": True}})
    assert getattr(service, getter)() is True
    getattr(service, setter)(enabled=False)
    assert sender.calls == [(get_opcode, None), (set_opcode, {"enable": False})]


def test_switch_defaults_to_off_on_an_empty_answer() -> None:
    service, _ = _service({0x421B: None})
    assert service.get_beamforming() is False


def test_ofdma() -> None:
    service, sender = _service({0x43B5: {"enable": False, "mode": "ofdma_mumimo"}})
    assert service.get_ofdma() == OfdmaSettings(enabled=False, mode="ofdma_mumimo")
    service.set_ofdma(enabled=True)
    service.set_ofdma(mode="ofdma")
    assert sender.calls[1:] == [(0x43B6, {"enable": True}), (0x43B6, {"mode": "ofdma"})]


def test_set_ofdma_needs_a_field() -> None:
    service, _ = _service()
    with pytest.raises(ValueError, match="Failed to set OFDMA"):
        service.set_ofdma()


def test_dedicated_backhaul() -> None:
    service, sender = _service({0x4310: {"enable_5g2": False}})
    assert service.get_dedicated_backhaul() == DedicatedBackhaul(band5_2=False, band6=None)
    service.set_dedicated_backhaul(band6=True)
    assert sender.calls[1] == (0x4311, {"enable_6g": True})
    with pytest.raises(ValueError, match="Failed to set dedicated backhaul"):
        service.set_dedicated_backhaul()


def test_coverage_type() -> None:
    service, sender = _service({0x43A0: {"coverage_type": "auto"}})
    assert service.get_coverage_type() == "auto"
    service.set_coverage_type("vertical")
    assert sender.calls[1] == (0x43A1, {"coverage_type": "vertical"})
    with pytest.raises(ValueError, match="Failed to set coverage type"):
        service.set_coverage_type("sideways")  # type: ignore[arg-type]


# Shape of an X20 v3.0 (firmware 1.4.0) answer to opcode 0x42F0.
_WIDTHS = {
    "band2_4": {
        "auto_switch": False,
        "bandwidth": 40,
        "configured_bandwidth": 40,
        "channel": "10",
        "auto_bandwidth": True,
        "swtich_limit": False,
        "auto_channel": True,
        "notice": False,
    },
    "band5": {
        "bandwidth": 80,
        "configured_bandwidth": 80,
        "support_bandwidth": [{"bandwidth": 160}, {"bandwidth": 80}, "junk"],
        "notice": False,
        "auto_switch": False,
        "channel": "48",
        "auto_channel": True,
    },
    "extra": "ignored",
}


def test_get_channel_widths() -> None:
    service, sender = _service({0x42F0: _WIDTHS})
    widths = service.get_channel_widths()
    assert sender.calls == [(0x42F0, None)]
    assert set(widths) == {"band2_4", "band5"}
    assert widths["band2_4"] == BandChannelWidth(
        band="band2_4",
        bandwidth=40,
        configured_bandwidth=40,
        auto_bandwidth=True,
        auto_switch=False,
        channel=10,
        auto_channel=True,
        supported_bandwidths=(),
    )
    assert widths["band5"].channel == 48
    assert widths["band5"].auto_bandwidth is False
    assert widths["band5"].supported_bandwidths == (160, 80)


def test_set_band_channel_sends_only_given_fields() -> None:
    service, sender = _service()
    service.set_band_channel("band5", channel=36, auto_channel=False)
    service.set_band_channel("band2_4", bandwidth=20, auto_bandwidth=False)
    assert sender.calls == [
        (0x42F1, {"band5": {"channel": 36, "auto_channel": False}}),
        (0x42F1, {"band2_4": {"bandwidth": 20, "auto_bandwidth": False}}),
    ]


def test_set_band_channel_validates() -> None:
    service, _ = _service()
    with pytest.raises(ValueError, match="unknown band"):
        service.set_band_channel("band7", channel=1)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="pass at least one"):
        service.set_band_channel("band5")


def test_channel_switch_status() -> None:
    service, sender = _service({0x42F2: {"status": "success"}})
    assert service.get_channel_switch_status() == "success"
    assert sender.calls == [(0x42F2, None)]


# Shape of an X20 v3.0 answer to opcode 0x4215 ("remaing_time" is the router's spelling).
_WPS = {
    "wps_list": [
        {
            "client_accessed": False,
            "remaing_time": 0,
            "last_error_code": 0,
            "wps_state": "idle",
            "device_id": "AAAA",
        },
        {"client_accessed": True, "remaing_time": 87, "wps_state": "scanning", "device_id": "BBBB"},
    ],
    "scanning_time": 120,
}


def test_get_wps() -> None:
    service, _ = _service({0x4215: _WPS})
    status = service.get_wps()
    assert status == WpsStatus(
        scanning_time=120,
        nodes=(
            WpsNode(
                device_id="AAAA",
                state="idle",
                client_accessed=False,
                remaining_time=0,
                last_error_code=0,
            ),
            WpsNode(
                device_id="BBBB",
                state="scanning",
                client_accessed=True,
                remaining_time=87,
                last_error_code=0,
            ),
        ),
    )
    assert status.is_scanning


def test_start_and_stop_wps() -> None:
    service, sender = _service()
    service.start_wps()
    service.start_wps(["AAAA"])
    service.stop_wps()
    assert sender.calls == [
        (0x4216, {"enable": True}),
        (0x4216, {"enable": True, "wps_list": [{"device_id": "AAAA"}]}),
        (0x4216, {"enable": False}),
    ]


# Shape of an X20 v3.0 (firmware 1.4.0) answer to opcode 0x4009, credentials left out.
_WIRELESS = {
    "band2_4": {"host": {"enable": True}, "iot": {"enable": True, "encryption_mode": "wpa2+wpa"}},
    "band5_1": {"host": {"enable": True}, "iot": {"enable": False}},
    "band6": {"host": {"enable": True}},
    "is_eg": False,
}


def test_get_iot_network() -> None:
    service, sender = _service({0x4009: _WIRELESS})
    network = service.get_iot_network()
    assert network == IotNetwork(band2_4=True, band5=False, band5_2=None, band6=None)
    assert network.enabled is True
    assert sender.calls == [(0x4009, None)]
    assert IotNetwork(band2_4=False, band5=None, band5_2=None, band6=None).enabled is False


def test_set_iot_network_sends_only_the_given_bands() -> None:
    service, sender = _service()
    service.set_iot_network(band2_4=True, band5=False)
    assert sender.calls == [
        (0x4008, {"band2_4": {"iot": {"enable": True}}, "band5_1": {"iot": {"enable": False}}})
    ]
    with pytest.raises(ValueError, match="Failed to set IoT network"):
        service.set_iot_network()
