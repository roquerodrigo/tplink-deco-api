"""Public dataclasses returned by the SDK."""

from __future__ import annotations

from .address_reservation import AddressReservation, AddressReservationTable
from .anti_interference import (
    AntiInterferenceBand,
    AntiInterferenceSummary,
    ChannelOptimizationEvent,
    ChannelScore,
)
from .blocked_client import BlockedClient
from .channel_availability import ChannelAvailability, ChannelSample
from .client_device import ClientDevice
from .device import Device
from .device_mode import DeviceMode
from .dsl_status import DslStatus
from .endpoint_capability import CapabilityStatus, EndpointCapability
from .internet_status import InternetStatus, IpStatus
from .lan_ip import LanIp
from .log_type import LogType
from .login_result import LoginResult
from .mobile_status import MobileStatus
from .network_optimization import NetworkOptimizationStatus, NetworkScan, OptimizationItem
from .network_quality import NetworkQuality
from .network_totals import NetworkTotals
from .performance import Performance
from .signal_level import SignalLevel
from .system_log_page import SystemLogEntry, SystemLogPage
from .tdp_device import TdpDevice
from .time_settings import TimeSettings
from .wan_info import IpInfo, LanDetails, WanDetails, WanInfo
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

__all__ = [
    "AddressReservation",
    "AddressReservationTable",
    "AntiInterferenceBand",
    "AntiInterferenceSummary",
    "BlockedClient",
    "CapabilityStatus",
    "ChannelAvailability",
    "ChannelOptimizationEvent",
    "ChannelSample",
    "ChannelScore",
    "ClientDevice",
    "Device",
    "DeviceMode",
    "DslStatus",
    "EndpointCapability",
    "InternetStatus",
    "IotHost",
    "IpInfo",
    "IpStatus",
    "LanDetails",
    "LanIp",
    "LogType",
    "LoginResult",
    "MloHost",
    "MobileStatus",
    "NetworkOptimizationStatus",
    "NetworkQuality",
    "NetworkScan",
    "NetworkTotals",
    "OptimizationItem",
    "Performance",
    "SignalLevel",
    "SystemLogEntry",
    "SystemLogPage",
    "TdpDevice",
    "TimeSettings",
    "WanDetails",
    "WanInfo",
    "WirelessBridge",
    "WirelessPower",
    "WlanBackhaul",
    "WlanBand",
    "WlanBandName",
    "WlanConfig",
    "WlanGuest",
    "WlanHost",
]
