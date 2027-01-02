"""Public dataclasses returned by the SDK."""

from __future__ import annotations

from .access_control import AccessControl
from .address_reservation import AddressReservation, AddressReservationTable
from .allow_list import AllowList
from .anti_interference import (
    AntiInterferenceBand,
    AntiInterferenceSummary,
    ChannelOptimizationEvent,
    ChannelScore,
)
from .antivirus_allow_list import AntivirusAllowList
from .app_message import AppMessage
from .auto_update import AutoUpdate
from .automation_task import AutomationTask
from .band_channel_width import BandChannelWidth
from .bandwidth_limit import BandwidthLimit
from .blocked_client import BlockedClient
from .camera_security import CameraSecurity
from .channel_availability import ChannelAvailability, ChannelSample
from .client_device import ClientDevice
from .client_link import ClientLink
from .client_speed import ClientSpeed
from .ddns_status import DdnsStatus
from .dedicated_backhaul import DedicatedBackhaul
from .device import Device
from .device_mode import DeviceMode
from .device_speed import DeviceSpeed
from .dhcp_lease import DhcpLease
from .dhcp_server import DhcpServer
from .dsl_status import DslStatus
from .eco_mode import EcoMode
from .endpoint_capability import CapabilityStatus, EndpointCapability
from .family_time import FamilyTime
from .firewall_rule import FirewallRule
from .firmware_update import FirmwareUpdate
from .homeshield_subscription import HomeShieldSubscription
from .internet_status import InternetStatus, IpStatus
from .iot_device import IotDevice
from .iot_network import IotNetwork
from .iptv_settings import IptvSettings
from .lan_ip import LanIp
from .led_settings import LedSettings
from .log_type import LogType
from .login_result import LoginResult
from .mobile_status import MobileStatus
from .named_client import NamedClient
from .network_optimization import NetworkOptimizationStatus, NetworkScan, OptimizationItem
from .network_quality import NetworkQuality
from .network_totals import NetworkTotals
from .ofdma_settings import OfdmaSettings
from .parental_profile import ParentalProfile
from .parental_profiles import ParentalProfiles
from .performance import Performance
from .port_forwarding_rule import PortForwardingRule
from .protection_settings import ProtectionSettings
from .qos_settings import QosSettings
from .reboot_schedule import RebootSchedule
from .route import Route
from .signal_level import SignalLevel
from .smart_action_run import SmartActionRun
from .smart_scene import SmartScene
from .space import Space
from .static_routes import StaticRoutes
from .system_log_page import SystemLogEntry, SystemLogPage
from .tdp_device import TdpDevice
from .time_settings import TimeSettings
from .upgrade_progress import UpgradeProgress
from .upgrade_sync import UpgradeSync
from .vpn_client import VpnClient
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
    "AccessControl",
    "AddressReservation",
    "AddressReservationTable",
    "AllowList",
    "AntiInterferenceBand",
    "AntiInterferenceSummary",
    "AntivirusAllowList",
    "AppMessage",
    "AutoUpdate",
    "AutomationTask",
    "BandChannelWidth",
    "BandwidthLimit",
    "BlockedClient",
    "CameraSecurity",
    "CapabilityStatus",
    "ChannelAvailability",
    "ChannelOptimizationEvent",
    "ChannelSample",
    "ChannelScore",
    "ClientDevice",
    "ClientLink",
    "ClientSpeed",
    "DdnsStatus",
    "DedicatedBackhaul",
    "Device",
    "DeviceMode",
    "DeviceSpeed",
    "DhcpLease",
    "DhcpServer",
    "DslStatus",
    "EcoMode",
    "EndpointCapability",
    "FamilyTime",
    "FirewallRule",
    "FirmwareUpdate",
    "HomeShieldSubscription",
    "InternetStatus",
    "IotDevice",
    "IotHost",
    "IotNetwork",
    "IpInfo",
    "IpStatus",
    "IptvSettings",
    "LanDetails",
    "LanIp",
    "LedSettings",
    "LogType",
    "LoginResult",
    "MloHost",
    "MobileStatus",
    "NamedClient",
    "NetworkOptimizationStatus",
    "NetworkQuality",
    "NetworkScan",
    "NetworkTotals",
    "OfdmaSettings",
    "OptimizationItem",
    "ParentalProfile",
    "ParentalProfiles",
    "Performance",
    "PortForwardingRule",
    "ProtectionSettings",
    "QosSettings",
    "RebootSchedule",
    "Route",
    "SignalLevel",
    "SmartActionRun",
    "SmartScene",
    "Space",
    "StaticRoutes",
    "SystemLogEntry",
    "SystemLogPage",
    "TdpDevice",
    "TimeSettings",
    "UpgradeProgress",
    "UpgradeSync",
    "VpnClient",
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
