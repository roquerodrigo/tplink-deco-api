"""Client for the features the Deco app reaches over TMP instead of the web API."""

from __future__ import annotations

import hashlib
import logging
import time
from collections.abc import Mapping
from types import MappingProxyType
from typing import TYPE_CHECKING, Protocol, Self

from ._json import get_int, get_str
from .exceptions import AuthenticationError, DecoError
from .models.anti_interference import objects
from .models.tdp_device import DEFAULT_TMP_PORT
from .services.client_access_service import ClientAccessService
from .services.eco_service import EcoService
from .services.firmware_service import FirmwareService
from .services.homeshield_service import HomeShieldService
from .services.mesh_service import MeshService
from .services.network_optimization_service import NetworkOptimizationService
from .services.qos_service import QosService
from .services.router_service import RouterService
from .services.smart_home_service import SmartHomeService
from .services.wireless_feature_service import WirelessFeatureService
from .tmp.session import TmpSession
from .tmp.ssh import open_ssh_stream, ssh_username
from .tmp.tdp import discover

if TYPE_CHECKING:
    from collections.abc import Callable
    from types import TracebackType

    from ._json import JsonValue
    from .models.tdp_device import TdpDevice
    from .tmp.stream import ByteStream

log: logging.Logger = logging.getLogger("tplink_deco_api.app_client")

OPCODE_COMPONENT_NEGOTIATE = 0x4001

_COMPONENT_ANTI_INTERFERENCE = "anti_interference"
_COMPONENT_NETWORK_OPTIMIZATION = "network_optimization"


class Connector(Protocol):
    """Opens the byte stream to the router's TMP server."""

    def __call__(
        self, host: str, port: int, username: str, password: str, timeout: float
    ) -> ByteStream:
        """Log in and return a connected stream."""


type Discoverer = Callable[[str, float], TdpDevice]


class DecoAppClient:
    """Talks to a Deco the way the Deco app does: SSH on port 20001, then TMP.

    Log in with the TP-Link ID that owns the mesh (``email`` and its
    password). The web API that :class:`~tplink_deco_api.DecoClient` uses
    does not offer channel optimization on recent firmware; this client does.
    Use it as a context manager, or call :meth:`connect` and :meth:`close`.
    """

    def __init__(  # noqa: PLR0913 - credentials plus injectable transport seams
        self,
        host: str,
        email: str,
        password: str,
        *,
        timeout: float = 10.0,
        connector: Connector = open_ssh_stream,
        discoverer: Discoverer = discover,
        clock: Callable[[], float] = time.time,
    ) -> None:
        if not email:
            message = "Failed to create DecoAppClient: email is empty"
            raise ValueError(message)
        if not password:
            message = "Failed to create DecoAppClient: password is empty"
            raise ValueError(message)
        self._host = host
        self._email = email
        self._password = password
        self._timeout = timeout
        self._connector = connector
        self._discoverer = discoverer
        self._clock = clock
        self._session: TmpSession | None = None
        self._device: TdpDevice | None = None
        self._components: Mapping[str, int] = MappingProxyType({})
        self._optimization = NetworkOptimizationService(self.request)
        self._mesh = MeshService(self.request)
        self._wireless = WirelessFeatureService(self.request)
        self._eco = EcoService(self.request)
        self._clients = ClientAccessService(self.request)
        self._firmware = FirmwareService(self.request)
        self._qos = QosService(self.request)
        self._homeshield = HomeShieldService(self.request)
        self._smart_home = SmartHomeService(self.request)
        self._router = RouterService(self.request)

    @property
    def optimization(self) -> NetworkOptimizationService:
        """Scan channels and optimize the mesh."""
        return self._optimization

    @property
    def mesh(self) -> MeshService:
        """The mesh's Deco units."""
        return self._mesh

    @property
    def wireless(self) -> WirelessFeatureService:
        """Radio settings: channel and width, beamforming, OFDMA, backhaul, WPS."""
        return self._wireless

    @property
    def eco(self) -> EcoService:
        """LEDs, eco mode and Wi-Fi schedule."""
        return self._eco

    @property
    def clients(self) -> ClientAccessService:
        """Client speeds, access control, allow list, leases and notifications."""
        return self._clients

    @property
    def firmware(self) -> FirmwareService:
        """Firmware updates, automatic updates and the reboot schedule."""
        return self._firmware

    @property
    def qos(self) -> QosService:
        """QoS mode, priorities and line bandwidth."""
        return self._qos

    @property
    def homeshield(self) -> HomeShieldService:
        """Parental-control profiles, family time and antivirus."""
        return self._homeshield

    @property
    def smart_home(self) -> SmartHomeService:
        """Smart-home devices, spaces, scenes and automations."""
        return self._smart_home

    @property
    def router(self) -> RouterService:
        """Router-mode services: UPnP, SIP ALG, DHCP, NAT, routes, DDNS, VPN client."""
        return self._router

    @property
    def device(self) -> TdpDevice | None:
        """What the router announced over TDP, or ``None`` if it did not answer."""
        return self._device

    @property
    def components(self) -> Mapping[str, int]:
        """TMP components the router supports, with their version, after :meth:`connect`."""
        return self._components

    @property
    def supports_anti_interference(self) -> bool:
        """Whether the router offers the AI anti-interference optimization."""
        return _COMPONENT_ANTI_INTERFERENCE in self._components

    @property
    def supports_network_optimization(self) -> bool:
        """Whether the router offers the classic scan-and-optimize."""
        return _COMPONENT_NETWORK_OPTIMIZATION in self._components

    def __enter__(self) -> Self:
        self.connect()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()

    def connect(self) -> None:
        """Discover the router, log in over SSH, open TMP and read its components."""
        self.close()
        self._device = self._discover()
        port = self._device.tmp_port if self._device else DEFAULT_TMP_PORT
        digest = self._device.need_account_digest if self._device else True
        username = ssh_username(self._email, digest=digest)
        stream = self._connector(self._host, port, username, self._password, self._timeout)
        session = TmpSession(stream, clock=self._clock)
        try:
            session.open()
            self._session = session
            self._components = self._negotiate()
        except BaseException:
            self._session = None
            session.close()
            raise
        log.info("TMP session open with %s (%d components)", self._host, len(self._components))

    def close(self) -> None:
        """End the TMP session and close the SSH connection, if open."""
        session, self._session = self._session, None
        if session is not None:
            session.close()

    def is_connected(self) -> bool:
        """Return ``True`` while a TMP session is open."""
        return self._session is not None

    def ping(self) -> None:
        """Keep an idle session alive; the router drops it after a few silent seconds."""
        self._require_session().ping()

    def request(self, opcode: int, params: Mapping[str, JsonValue] | None = None) -> JsonValue:
        """Send a raw TMP request and return its ``result``."""
        return self._require_session().request(opcode, params)

    def _discover(self) -> TdpDevice | None:
        try:
            return self._discoverer(self._host, self._timeout)
        except DecoError as exc:
            log.warning("TDP discovery of %s failed, using defaults: %s", self._host, exc)
            return None

    def _negotiate(self) -> Mapping[str, int]:
        params: dict[str, JsonValue] = {
            "role": "ROLE_OWNER",
            "username": hashlib.sha256(self._email.encode()).hexdigest(),
        }
        result = self.request(OPCODE_COMPONENT_NEGOTIATE, params)
        components: dict[str, int] = {}
        listing = result.get("component_list") if isinstance(result, Mapping) else None
        for item in objects(listing):
            name = get_str(item, "id") or get_str(item, "component")
            if name:
                components[name] = get_int(item, "ver_code")
        return MappingProxyType(components)

    def _require_session(self) -> TmpSession:
        if self._session is None:
            message = "Failed to send TMP request: not connected, call connect() first"
            raise AuthenticationError(message)
        return self._session
