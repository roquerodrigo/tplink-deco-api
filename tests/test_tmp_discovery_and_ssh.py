"""Unit tests for TDP discovery and the SSH stream that carries TMP."""

from __future__ import annotations

import hashlib
import json
import socket
import struct
import zlib
from typing import TYPE_CHECKING, Self

import paramiko
import pytest

from tplink_deco_api import AuthenticationError, TdpDevice, TransportError
from tplink_deco_api.tmp import ssh, tdp

if TYPE_CHECKING:
    from collections.abc import Callable

_REPLY = {
    "error_code": 0,
    "result": {
        "mac": "AA:BB:CC:DD:EE:00",
        "tmp_port": [20001],
        "hardware_version": "3.0",
        "need_account_digest": True,
        "ip": "192.168.68.11",
        "device_type": "HOMEWIFISYSTEM",
        "role": "master",
        "device_model": "X20",
        "factory_default": False,
    },
}


def _reply_bytes(payload: bytes) -> bytes:
    header = struct.pack(">BBHHBBII", 2, 0, 1, len(payload), 0x21, 0, 1234, 0x5A6B7C8D)
    return header[:12] + struct.pack(">I", zlib.crc32(header + payload)) + payload


def test_build_probe_is_a_unicast_mesh_discovery_with_valid_crc() -> None:
    probe = tdp.build_probe(0x0ABCDEF)
    version, reserved, opcode, length, flags, sub, serial, crc = struct.unpack(">BBHHBBII", probe)
    assert (version, reserved, opcode, length, flags, sub, serial) == (
        2,
        0,
        1,
        0,
        0x21,
        0,
        0x0ABCDEF,
    )
    expected = zlib.crc32(probe[:12] + struct.pack(">I", 0x5A6B7C8D))
    assert crc == expected


def test_parse_reply_reads_the_mesh_device() -> None:
    device = tdp.parse_reply(_reply_bytes(json.dumps(_REPLY).encode()))
    assert device == TdpDevice(
        ip="192.168.68.11",
        mac="AA:BB:CC:DD:EE:00",
        model="X20",
        hardware_version="3.0",
        role="master",
        tmp_port=20001,
        need_account_digest=True,
        factory_default=False,
    )


def test_parse_reply_defaults_port_when_missing() -> None:
    reply = {"error_code": 0, "result": {"ip": "10.0.0.1"}}
    device = tdp.parse_reply(_reply_bytes(json.dumps(reply).encode()))
    assert device.tmp_port == 20001
    assert device.need_account_digest is False


@pytest.mark.parametrize("raw", [b"short", _reply_bytes(b"not json")])
def test_parse_reply_rejects_garbage(raw: bytes) -> None:
    with pytest.raises(TransportError, match="TDP"):
        tdp.parse_reply(raw)


def test_parse_reply_rejects_error_code() -> None:
    raw = _reply_bytes(json.dumps({"error_code": -1}).encode())
    with pytest.raises(TransportError, match="TDP"):
        tdp.parse_reply(raw)


class _FakeUdp:
    def __init__(self, reply: bytes | None) -> None:
        self.reply = reply
        self.sent: list[tuple[bytes, tuple[str, int]]] = []
        self.timeout: float | None = None
        self.closed = False

    def settimeout(self, value: float) -> None:
        self.timeout = value

    def sendto(self, data: bytes, address: tuple[str, int]) -> int:
        self.sent.append((data, address))
        return len(data)

    def recvfrom(self, size: int) -> tuple[bytes, tuple[str, int]]:
        del size
        if self.reply is None:
            raise TimeoutError
        return self.reply, ("192.168.68.11", 20002)

    def close(self) -> None:
        self.closed = True

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()


def _patch_socket(monkeypatch: pytest.MonkeyPatch, fake: _FakeUdp) -> None:
    def factory(family: int, kind: int) -> _FakeUdp:
        assert (family, kind) == (socket.AF_INET, socket.SOCK_DGRAM)
        return fake

    monkeypatch.setattr(tdp.socket, "socket", factory)


def test_discover_sends_probe_to_udp_20002(monkeypatch: pytest.MonkeyPatch) -> None:
    fake = _FakeUdp(_reply_bytes(json.dumps(_REPLY).encode()))
    _patch_socket(monkeypatch, fake)
    device = tdp.discover("192.168.68.11", timeout=2.5)
    assert device.model == "X20"
    assert fake.sent[0][1] == ("192.168.68.11", 20002)
    assert fake.timeout == 2.5
    assert fake.closed is True


def test_discover_times_out(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_socket(monkeypatch, _FakeUdp(None))
    with pytest.raises(TransportError, match="TDP"):
        tdp.discover("192.168.68.11", timeout=0.1)


def test_ssh_username_plain_and_digest() -> None:
    email = "someone@example.com"
    assert ssh.ssh_username(email, digest=False) == email
    assert ssh.ssh_username(email, digest=True) == hashlib.sha1(email.encode()).hexdigest()


class _FakeChannel:
    def __init__(self) -> None:
        self.timeout: float | None = None
        self.closed = False
        self.sent = b""

    def settimeout(self, value: float) -> None:
        self.timeout = value

    def sendall(self, data: bytes) -> None:
        self.sent += data

    def recv(self, size: int) -> bytes:
        del size
        raise TimeoutError

    def close(self) -> None:
        self.closed = True


class _FakeSocket:
    def __init__(self, address: tuple[str, int], timeout: float) -> None:
        self.address = address
        self.timeout = timeout


class _FakeTransport:
    instances: list[_FakeTransport] = []  # noqa: RUF012 - test registry

    def __init__(self, sock: _FakeSocket) -> None:
        self.sock = sock
        self.auth: tuple[str, str] | None = None
        self.channel = _FakeChannel()
        self.channel_args: tuple[str, tuple[str, int], tuple[str, int]] | None = None
        self.closed = False
        self.fail_auth: Exception | None = None
        self.fail_connect: Exception | None = None
        _FakeTransport.instances.append(self)

    def start_client(self, timeout: float) -> None:
        del timeout
        if self.fail_connect:
            raise self.fail_connect

    def auth_password(self, username: str, password: str) -> list[str]:
        if self.fail_auth:
            raise self.fail_auth
        self.auth = (username, password)
        return []

    def open_channel(
        self,
        kind: str,
        dest_addr: tuple[str, int],
        src_addr: tuple[str, int],
        timeout: float,
    ) -> _FakeChannel:
        del timeout
        self.channel_args = (kind, dest_addr, src_addr)
        return self.channel

    def close(self) -> None:
        self.closed = True


def _patch_transport(
    monkeypatch: pytest.MonkeyPatch, setup: Callable[[_FakeTransport], None] | None = None
) -> None:
    _FakeTransport.instances = []

    def factory(sock: _FakeSocket) -> _FakeTransport:
        transport = _FakeTransport(sock)
        if setup:
            setup(transport)
        return transport

    monkeypatch.setattr(ssh.socket, "create_connection", _FakeSocket)
    monkeypatch.setattr(ssh.paramiko, "Transport", factory)


def test_open_ssh_stream_forwards_to_tmp_server(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_transport(monkeypatch)
    stream = ssh.open_ssh_stream("192.168.68.11", 20001, "user", "secret", timeout=4.0)
    transport = _FakeTransport.instances[0]
    assert transport.sock.address == ("192.168.68.11", 20001)
    assert transport.sock.timeout == 4.0
    assert transport.auth == ("user", "secret")
    assert transport.channel_args == (
        "direct-tcpip",
        ("127.0.0.1", 20002),
        ("127.0.0.1", 0),
    )
    assert transport.channel.timeout == 4.0
    stream.sendall(b"abc")
    assert transport.channel.sent == b"abc"
    with pytest.raises(TransportError, match="timed out"):
        stream.recv(4)
    stream.close()
    assert transport.channel.closed is True
    assert transport.closed is True


def test_open_ssh_stream_maps_bad_password(monkeypatch: pytest.MonkeyPatch) -> None:
    def setup(transport: _FakeTransport) -> None:
        transport.fail_auth = paramiko.AuthenticationException("denied")

    _patch_transport(monkeypatch, setup)
    with pytest.raises(AuthenticationError, match="SSH"):
        ssh.open_ssh_stream("h", 20001, "user", "bad", timeout=1.0)
    assert _FakeTransport.instances[0].closed is True


def test_open_ssh_stream_reports_router_lockout(monkeypatch: pytest.MonkeyPatch) -> None:
    def setup(transport: _FakeTransport) -> None:
        transport.fail_auth = paramiko.BadAuthenticationType(
            "locked", ["lockedMinute:5", "remainAttempts:0", "failedAttempts:10"]
        )

    _patch_transport(monkeypatch, setup)
    with pytest.raises(AuthenticationError, match="lockedMinute:5"):
        ssh.open_ssh_stream("h", 20001, "user", "bad", timeout=1.0)


def test_open_ssh_stream_maps_connection_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    def setup(transport: _FakeTransport) -> None:
        transport.fail_connect = paramiko.SSHException("reset")

    _patch_transport(monkeypatch, setup)
    with pytest.raises(TransportError, match="SSH"):
        ssh.open_ssh_stream("h", 20001, "user", "pw", timeout=1.0)


def test_open_ssh_stream_maps_socket_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    def factory(address: tuple[str, int], timeout: float) -> _FakeSocket:
        del address, timeout
        message = "unreachable"
        raise OSError(message)

    monkeypatch.setattr(ssh.socket, "create_connection", factory)
    with pytest.raises(TransportError, match="SSH"):
        ssh.open_ssh_stream("h", 20001, "user", "pw", timeout=1.0)


def test_stream_recv_maps_closed_channel(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_transport(monkeypatch)
    stream = ssh.open_ssh_stream("h", 20001, "user", "pw", timeout=1.0)

    def broken(size: int) -> bytes:
        del size
        message = "closed"
        raise OSError(message)

    _FakeTransport.instances[0].channel.recv = broken  # type: ignore[method-assign]
    with pytest.raises(TransportError, match="SSH"):
        stream.recv(1)


def test_stream_sendall_maps_broken_channel(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_transport(monkeypatch)
    stream = ssh.open_ssh_stream("h", 20001, "user", "pw", timeout=1.0)

    def broken(data: bytes) -> None:
        del data
        message = "broken pipe"
        raise OSError(message)

    _FakeTransport.instances[0].channel.sendall = broken  # type: ignore[method-assign]
    with pytest.raises(TransportError, match="SSH"):
        stream.sendall(b"x")
