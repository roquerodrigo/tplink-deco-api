"""Services grouped by the router feature they read and change."""

from __future__ import annotations

from .address_reservation_service import AddressReservationService
from .capability_service import CapabilityService
from .client_access_service import AccessControlMode, ClientAccessService
from .client_service import ClientService
from .device_service import DeviceService
from .eco_service import EcoService, PowerType, ScheduleMode
from .firmware_service import FirmwareService, RebootMode
from .homeshield_service import HomeShieldService
from .mesh_service import MeshService
from .network_optimization_service import (
    AntiInterferenceOperation,
    NetworkOptimizationService,
    SummaryDate,
)
from .network_service import NetworkService
from .qos_service import QosMode, QosPriority, QosService
from .router_service import RouterService
from .smart_home_service import SmartHomeService
from .wireless_feature_service import CoverageType, OfdmaMode, WifiBand, WirelessFeatureService
from .wireless_service import WirelessService

__all__ = [
    "AccessControlMode",
    "AddressReservationService",
    "AntiInterferenceOperation",
    "CapabilityService",
    "ClientAccessService",
    "ClientService",
    "CoverageType",
    "DeviceService",
    "EcoService",
    "FirmwareService",
    "HomeShieldService",
    "MeshService",
    "NetworkOptimizationService",
    "NetworkService",
    "OfdmaMode",
    "PowerType",
    "QosMode",
    "QosPriority",
    "QosService",
    "RebootMode",
    "RouterService",
    "ScheduleMode",
    "SmartHomeService",
    "SummaryDate",
    "WifiBand",
    "WirelessFeatureService",
    "WirelessService",
]
