"""Radio settings the Deco app changes over TMP and the web API does not offer."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from .._json import get_bool, get_str
from ..models.band_channel_width import BandChannelWidth
from ..models.dedicated_backhaul import DedicatedBackhaul
from ..models.iot_network import IotNetwork
from ..models.ofdma_settings import OfdmaSettings
from ..models.wps_status import WpsStatus
from ._tmp import as_object, present, require_choice, require_fields

if TYPE_CHECKING:
    from collections.abc import Sequence

    from .._json import JsonValue
    from ._tmp import TmpRequestSender

type WifiBand = Literal["band2_4", "band5", "band5_2", "band6", "band6_2"]
type CoverageType = Literal["auto", "horizontal", "vertical"]
type OfdmaMode = Literal["ofdma", "ofdma_mumimo"]

OPCODE_WIRELESS_SET = 0x4008
OPCODE_WIRELESS_GET = 0x4009
OPCODE_BEAMFORMING_GET = 0x421B
OPCODE_BEAMFORMING_SET = 0x421C
OPCODE_WPS_GET = 0x4215
OPCODE_WPS_SET = 0x4216
OPCODE_CHANNEL_WIDTH_GET = 0x42F0
OPCODE_CHANNEL_WIDTH_SET = 0x42F1
OPCODE_CHANNEL_SWITCH_STATUS = 0x42F2
OPCODE_CLIENT_ISOLATION_GET = 0x4302
OPCODE_CLIENT_ISOLATION_SET = 0x4303
OPCODE_DEDICATED_BACKHAUL_GET = 0x4310
OPCODE_DEDICATED_BACKHAUL_SET = 0x4311
OPCODE_CHANNEL_LIMITS_GET = 0x4390
OPCODE_CHANNEL_LIMITS_SET = 0x4391
OPCODE_COVERAGE_GET = 0x43A0
OPCODE_COVERAGE_SET = 0x43A1
OPCODE_OFDMA_GET = 0x43B5
OPCODE_OFDMA_SET = 0x43B6

_BANDS: frozenset[str] = frozenset({"band2_4", "band5", "band5_2", "band6", "band6_2"})
_COVERAGE: frozenset[str] = frozenset({"auto", "horizontal", "vertical"})
_OFDMA_MODES: frozenset[str] = frozenset({"ofdma", "ofdma_mumimo"})


class WirelessFeatureService:
    """Beamforming, OFDMA, channel width and channel, backhaul, coverage and WPS.

    Setters send only the fields given, as the app does; the router keeps the
    rest. Changing radio settings can drop Wi-Fi clients for a few seconds.
    """

    def __init__(self, send: TmpRequestSender) -> None:
        self._send = send

    def get_beamforming(self) -> bool:
        """Return whether beamforming is on."""
        return self._get_switch(OPCODE_BEAMFORMING_GET)

    def set_beamforming(self, *, enabled: bool) -> None:
        """Turn beamforming on or off."""
        self._send(OPCODE_BEAMFORMING_SET, {"enable": enabled})

    def get_client_isolation(self) -> bool:
        """Return whether Wi-Fi clients are kept from reaching each other."""
        return self._get_switch(OPCODE_CLIENT_ISOLATION_GET)

    def set_client_isolation(self, *, enabled: bool) -> None:
        """Turn client isolation on or off."""
        self._send(OPCODE_CLIENT_ISOLATION_SET, {"enable": enabled})

    def get_channel_limits(self) -> bool:
        """Return whether the app's "channel limits" switch is on."""
        return self._get_switch(OPCODE_CHANNEL_LIMITS_GET)

    def set_channel_limits(self, *, enabled: bool) -> None:
        """Turn the "channel limits" switch on or off."""
        self._send(OPCODE_CHANNEL_LIMITS_SET, {"enable": enabled})

    def get_ofdma(self) -> OfdmaSettings:
        """Return whether OFDMA is on and in which mode."""
        return OfdmaSettings.from_api(as_object(self._send(OPCODE_OFDMA_GET, None)))

    def set_ofdma(self, *, enabled: bool | None = None, mode: OfdmaMode | None = None) -> None:
        """Turn OFDMA on or off and/or choose ``ofdma`` or ``ofdma_mumimo``."""
        if mode is not None:
            require_choice(mode, _OFDMA_MODES, "set OFDMA", "mode")
        params = present(enable=enabled, mode=mode)
        require_fields(params, "set OFDMA")
        self._send(OPCODE_OFDMA_SET, params)

    def get_dedicated_backhaul(self) -> DedicatedBackhaul:
        """Return which radios are reserved for the mesh backhaul."""
        result = as_object(self._send(OPCODE_DEDICATED_BACKHAUL_GET, None))
        return DedicatedBackhaul.from_api(result)

    def set_dedicated_backhaul(
        self, *, band5_2: bool | None = None, band6: bool | None = None
    ) -> None:
        """Reserve (or free) the second 5 GHz radio and/or the 6 GHz radio."""
        params = present(enable_5g2=band5_2, enable_6g=band6)
        require_fields(params, "set dedicated backhaul")
        self._send(OPCODE_DEDICATED_BACKHAUL_SET, params)

    def get_coverage_type(self) -> str:
        """Return the antenna coverage: ``auto``, ``horizontal`` or ``vertical``."""
        return get_str(as_object(self._send(OPCODE_COVERAGE_GET, None)), "coverage_type")

    def set_coverage_type(self, coverage: CoverageType) -> None:
        """Point the antennas: ``auto``, ``horizontal`` or ``vertical``."""
        require_choice(coverage, _COVERAGE, "set coverage type", "coverage")
        self._send(OPCODE_COVERAGE_SET, {"coverage_type": coverage})

    def get_channel_widths(self) -> dict[str, BandChannelWidth]:
        """Return the channel and channel width of each band, keyed by band."""
        result = as_object(self._send(OPCODE_CHANNEL_WIDTH_GET, None))
        return {
            band: BandChannelWidth.from_api(band, as_object(value))
            for band, value in result.items()
            if band in _BANDS
        }

    def set_band_channel(
        self,
        band: WifiBand,
        *,
        bandwidth: int | None = None,
        auto_bandwidth: bool | None = None,
        channel: int | None = None,
        auto_channel: bool | None = None,
    ) -> None:
        """Set the width (MHz) and/or the channel of one band.

        Pass ``auto_channel=False`` with ``channel`` to fix a channel, or
        ``auto_channel=True`` to hand the choice back to the router. Poll
        :meth:`get_channel_switch_status` to follow the change.

        The app only offers a manual channel when :meth:`get_channel_widths`
        lists ``supported_bandwidths`` for the band. Without them the router
        refuses it: an X20 v3.0 on firmware 1.4.0 answers ``ApiError``
        (``error_code=1``), and its web API refuses the channel too.
        """
        require_choice(band, _BANDS, "set band channel", "band")
        settings = present(
            bandwidth=bandwidth,
            auto_bandwidth=auto_bandwidth,
            channel=channel,
            auto_channel=auto_channel,
        )
        require_fields(settings, "set band channel")
        self._send(OPCODE_CHANNEL_WIDTH_SET, {band: settings})

    def get_channel_switch_status(self) -> str:
        """Return the state of the last channel change (``success`` when done)."""
        return get_str(as_object(self._send(OPCODE_CHANNEL_SWITCH_STATUS, None)), "status")

    def get_iot_network(self) -> IotNetwork:
        """Return which bands broadcast the IoT network."""
        return IotNetwork.from_api(as_object(self._send(OPCODE_WIRELESS_GET, None)))

    def set_iot_network(
        self,
        *,
        band2_4: bool | None = None,
        band5: bool | None = None,
        band5_2: bool | None = None,
        band6: bool | None = None,
    ) -> None:
        """Turn the IoT network on or off on each band given.

        Smart-home devices mostly use 2.4 GHz; the app turns that band on
        when the IoT network is switched on.
        """
        bands = present(band2_4=band2_4, band5_1=band5, band5_2=band5_2, band6=band6)
        require_fields(bands, "set IoT network")
        self._send(
            OPCODE_WIRELESS_SET,
            {band: {"iot": {"enable": enabled}} for band, enabled in bands.items()},
        )

    def get_wps(self) -> WpsStatus:
        """Return the WPS state of every unit."""
        return WpsStatus.from_api(as_object(self._send(OPCODE_WPS_GET, None)))

    def start_wps(self, device_ids: Sequence[str] | None = None) -> None:
        """Open a WPS window, on the given units (``Device`` ids) or on all."""
        params: dict[str, JsonValue] = {"enable": True}
        if device_ids:
            params["wps_list"] = [{"device_id": device_id} for device_id in device_ids]
        self._send(OPCODE_WPS_SET, params)

    def stop_wps(self) -> None:
        """Close any open WPS window."""
        self._send(OPCODE_WPS_SET, {"enable": False})

    def _get_switch(self, opcode: int) -> bool:
        return get_bool(as_object(self._send(opcode, None)), "enable")
