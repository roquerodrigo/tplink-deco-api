"""Public dataclasses returned by the SDK."""

from __future__ import annotations

from .address_reservation import AddressReservation, AddressReservationTable
from .anti_interference import (
    AntiInterferenceBand,
    AntiInterferenceSummary,
    ChannelOptimizationEvent,
    ChannelScore,
)
from .band_channel_width import BandChannelWidth
from .blocked_client import BlockedClient
from .channel_availability import ChannelAvailability, ChannelSample
from .client_device import ClientDevice
from .dedicated_backhaul import DedicatedBackhaul
from .device import Device
from .device_mode import DeviceMode
from .dsl_status import DslStatus
from .eco_mode import EcoMode
from .endpoint_capability import CapabilityStatus, EndpointCapability
from .internet_status import InternetStatus, IpStatus
from .lan_ip import LanIp
from .led_settings import LedSettings
from .log_type import LogType
from .login_result import LoginResult
from .mobile_status import MobileStatus
from .network_optimization import NetworkOptimizationStatus, NetworkScan, OptimizationItem
from .network_quality import NetworkQuality
from .network_totals import NetworkTotals
from .ofdma_settings import OfdmaSettings
from .performance import Performance
from .signal_level import SignalLevel
from .system_log_page import SystemLogEntry, SystemLogPage
from .tdp_device import TdpDevice
from .time_settings import TimeSettings
from .wan_info import IpInfo, LanDetails, WanDetails, WanInfo
from .wifi_schedule import WifiSchedule
from .wireless_bridge import WirelessBridge
from .wireless_power import WirelessPower
from .wlan_config import (
    IotHost,
    MloHost,
    WlanBackhaul,
    WlanBand,
    WlanBandName,
    WlanConfig,
    WlanGuest,
    WlanHost,
)
from .wps_node import WpsNode
from .wps_status import WpsStatus

__all__ = [
    "AddressReservation",
    "AddressReservationTable",
    "AntiInterferenceBand",
    "AntiInterferenceSummary",
    "BandChannelWidth",
    "BlockedClient",
    "CapabilityStatus",
    "ChannelAvailability",
    "ChannelOptimizationEvent",
    "ChannelSample",
    "ChannelScore",
    "ClientDevice",
    "DedicatedBackhaul",
    "Device",
    "DeviceMode",
    "DslStatus",
    "EcoMode",
    "EndpointCapability",
    "InternetStatus",
    "IotHost",
    "IpInfo",
    "IpStatus",
    "LanDetails",
    "LanIp",
    "LedSettings",
    "LogType",
    "LoginResult",
    "MloHost",
    "MobileStatus",
    "NetworkOptimizationStatus",
    "NetworkQuality",
    "NetworkScan",
    "NetworkTotals",
    "OfdmaSettings",
    "OptimizationItem",
    "Performance",
    "SignalLevel",
    "SystemLogEntry",
    "SystemLogPage",
    "TdpDevice",
    "TimeSettings",
    "WanDetails",
    "WanInfo",
    "WifiSchedule",
    "WirelessBridge",
    "WirelessPower",
    "WlanBackhaul",
    "WlanBand",
    "WlanBandName",
    "WlanConfig",
    "WlanGuest",
    "WlanHost",
    "WpsNode",
    "WpsStatus",
]
