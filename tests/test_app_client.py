"""Unit tests for ``DecoAppClient``: discovery, SSH login and component negotiation."""

from __future__ import annotations

import hashlib
import json

import pytest

from tests._tmp_wire import FakeRouter, json_router
from tplink_deco_api import (
    AuthenticationError,
    ClientAccessService,
    DecoAppClient,
    EcoService,
    FirmwareService,
    HomeShieldService,
    MeshService,
    NetworkOptimizationService,
    QosService,
    RouterService,
    SmartHomeService,
    TdpDevice,
    TransportError,
    WirelessFeatureService,
)

_EMAIL = "someone@example.com"
_NEGOTIATION = {
    "component_list": [
        {"id": "anti_interference", "ver_code": 1},
        {"component": "network_optimization", "ver_code": 2},
        {"id": 5},
        "junk",
    ]
}


def _device(*, digest: bool = True, port: int = 20001) -> TdpDevice:
    return TdpDevice(
        ip="192.168.68.11",
        mac="AA:BB:CC:DD:EE:00",
        model="X20",
        hardware_version="3.0",
        role="master",
        tmp_port=port,
        need_account_digest=digest,
        factory_default=False,
    )


class _Connector:
    def __init__(self, router: FakeRouter) -> None:
        self.router = router
        self.calls: list[tuple[str, int, str, str, float]] = []

    def __call__(
        self, host: str, port: int, username: str, password: str, timeout: float
    ) -> FakeRouter:
        self.calls.append((host, port, username, password, timeout))
        return self.router


def _client(router: FakeRouter, device: TdpDevice | Exception) -> tuple[DecoAppClient, _Connector]:
    connector = _Connector(router)

    def discoverer(host: str, timeout: float) -> TdpDevice:
        del host, timeout
        if isinstance(device, Exception):
            raise device
        return device

    client = DecoAppClient(
        "192.168.68.11",
        _EMAIL,
        "pw",
        timeout=3.0,
        connector=connector,
        discoverer=discoverer,
        clock=lambda: 1.0,
    )
    return client, connector


def test_connect_uses_digest_username_and_negotiates_components() -> None:
    router = json_router({0x4001: _NEGOTIATION})
    client, connector = _client(router, _device(digest=True, port=20005))
    client.connect()
    sha1 = hashlib.sha1(_EMAIL.encode()).hexdigest()
    assert connector.calls == [("192.168.68.11", 20005, sha1, "pw", 3.0)]
    negotiation = router.requests[1]
    assert negotiation[0] == 0x4001
    assert json.loads(negotiation[3])["params"] == {
        "role": "ROLE_OWNER",
        "username": hashlib.sha256(_EMAIL.encode()).hexdigest(),
    }
    assert client.components == {"anti_interference": 1, "network_optimization": 2}
    assert client.device == _device(digest=True, port=20005)
    assert client.supports_anti_interference is True
    assert client.supports_network_optimization is True


def test_connect_uses_plain_email_without_digest() -> None:
    client, connector = _client(json_router({0x4001: {}}), _device(digest=False))
    client.connect()
    assert connector.calls[0][2] == _EMAIL
    assert client.components == {}
    assert client.supports_anti_interference is False


def test_connect_falls_back_when_discovery_fails() -> None:
    client, connector = _client(json_router({0x4001: {}}), TransportError("no reply"))
    client.connect()
    sha1 = hashlib.sha1(_EMAIL.encode()).hexdigest()
    assert connector.calls[0][1:3] == (20001, sha1)
    assert client.device is None


def test_context_manager_closes_session() -> None:
    router = json_router({0x4001: {}, 0x4295: {"status": "idle"}})
    client, _ = _client(router, _device())
    with client as connected:
        assert connected.is_connected() is True
        assert isinstance(connected.optimization, NetworkOptimizationService)
        assert connected.optimization.get_status().status == "idle"
    assert router.closed is True
    assert client.is_connected() is False


def test_request_requires_connect() -> None:
    client, _ = _client(json_router({}), _device())
    with pytest.raises(AuthenticationError, match="connect"):
        client.request(0x4295)


def test_ping_and_close_are_safe() -> None:
    router = json_router({0x4001: {}})
    client, _ = _client(router, _device())
    client.close()
    client.connect()
    client.ping()
    client.close()
    client.close()
    assert router.closed is True


def test_connect_closes_stream_when_negotiation_fails() -> None:
    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del operation, data
        if opcode == 1:
            from tests._tmp_wire import business

            return [business(1, 5, tid, b"t")]
        return []

    router = FakeRouter(respond)
    client, _ = _client(router, _device())
    with pytest.raises(TransportError):
        client.connect()
    assert router.closed is True
    assert client.is_connected() is False


def test_rejects_blank_credentials() -> None:
    with pytest.raises(ValueError, match="email"):
        DecoAppClient("h", "", "pw")
    with pytest.raises(ValueError, match="password"):
        DecoAppClient("h", _EMAIL, "")


def test_feature_services_go_through_the_session() -> None:
    router = json_router(
        {
            0x4001: {},
            0x400F: {"device_list": [{"ip": "192.168.68.11", "role": "master"}]},
            0x421B: {"enable": True},
            0x401A: {"enable": False},
        }
    )
    client, _ = _client(router, _device())
    with client as connected:
        assert isinstance(connected.mesh, MeshService)
        assert isinstance(connected.wireless, WirelessFeatureService)
        assert isinstance(connected.eco, EcoService)
        assert isinstance(connected.clients, ClientAccessService)
        assert isinstance(connected.firmware, FirmwareService)
        assert isinstance(connected.qos, QosService)
        assert isinstance(connected.homeshield, HomeShieldService)
        assert isinstance(connected.smart_home, SmartHomeService)
        assert isinstance(connected.router, RouterService)
        assert connected.mesh.get_devices()[0].device_ip == "192.168.68.11"
        assert connected.wireless.get_beamforming() is True
        assert connected.eco.get_led().enabled is False
