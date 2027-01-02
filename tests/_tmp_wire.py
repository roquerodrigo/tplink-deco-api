"""Byte builders and a scripted fake router for the TMP unit tests.

The helpers build packets with ``struct`` straight from the layout in
``docs/protocol/tmp.md`` instead of reusing the SDK encoders, so the tests
check the SDK against the wire format and not against itself.
"""

from __future__ import annotations

import gzip
import json
import struct
import zlib
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from tplink_deco_api._json import JsonValue

CRC_PLACEHOLDER = 0x5A6B7C8D
PUSH = 2
PUSH_ACK = 3
PULL = 4
PULL_ACK = 5


def tmp_data(serial: int, payload: bytes, *, flags: int = 0, error: int = 0) -> bytes:
    """Build a TMP v1 DATA packet with a valid CRC."""
    header = struct.pack(
        ">BBBBHBBII", 1, 1, 5, 0, len(payload), flags, error, serial, CRC_PLACEHOLDER
    )
    crc = zlib.crc32(header + payload)
    return header[:12] + struct.pack(">I", crc) + payload


def business(  # noqa: PLR0913 - mirrors the eight fields of the v2 header
    opcode: int,
    operation: int,
    transaction_id: int,
    data: bytes,
    *,
    error: int = 0,
    total: int | None = None,
    offset: int = 0,
    checksum: int | None = None,
) -> bytes:
    """Build an AppBusiness v2 packet (header plus fragment data)."""
    whole_total = len(data) if total is None else total
    crc = (zlib.crc32(data) if data else 0) if checksum is None else checksum
    header = struct.pack(
        ">BBHBBHIII", 1, 2, opcode, operation, error, transaction_id, crc, whole_total, offset
    )
    return header + data


def split_tmp(packet: bytes) -> tuple[int, int, bytes]:
    """Return ``(type, serial, payload)`` of a TMP packet the client sent."""
    packet_type = packet[2]
    if len(packet) == 4:
        return packet_type, 0, b""
    (length,) = struct.unpack(">H", packet[4:6])
    (serial,) = struct.unpack(">I", packet[8:12])
    return packet_type, serial, packet[16 : 16 + length]


def split_business(payload: bytes) -> tuple[int, int, int, bytes]:
    """Return ``(opcode, operation, transaction_id, data)`` of a v2 packet."""
    _, _, opcode, operation, _, transaction_id, _, _, _ = struct.unpack(">BBHBBHIII", payload[:20])
    return opcode, operation, transaction_id, payload[20:]


def json_bytes(value: JsonValue) -> bytes:
    """Serialize a JSON value compactly."""
    return json.dumps(value, separators=(",", ":")).encode()


def gzipped(data: bytes) -> bytes:
    """Gzip ``data`` the way the router does."""
    return gzip.compress(data)


type Responder = Callable[[int, int, int, bytes], list[bytes]]


class FakeRouter:
    """In-memory byte stream that answers each client packet through ``responder``.

    ``responder(opcode, operation, transaction_id, data)`` returns the v2
    packets to send back; each is wrapped in a TMP DATA packet carrying the
    serial of the request it answers.
    """

    def __init__(self, responder: Responder) -> None:
        self._responder = responder
        self._incoming = bytearray()
        self.sent: list[bytes] = []
        self.requests: list[tuple[int, int, int, bytes]] = []
        self.closed = False

    def sendall(self, data: bytes) -> None:
        """Record a client packet and queue the router's reply."""
        self.sent.append(data)
        packet_type, serial, payload = split_tmp(data)
        if packet_type == 4:
            self._incoming += data
            return
        if packet_type != 5:
            return
        request = split_business(payload)
        self.requests.append(request)
        for reply in self._responder(*request):
            self._incoming += tmp_data(serial, reply)

    def recv(self, size: int) -> bytes:
        """Hand back up to ``size`` queued bytes, one byte short to exercise re-reads."""
        chunk = bytes(self._incoming[: max(1, min(size, len(self._incoming)) - 1) or 1])
        del self._incoming[: len(chunk)]
        return chunk

    def close(self) -> None:
        """Mark the stream closed."""
        self.closed = True


def json_router(results: dict[int, JsonValue]) -> FakeRouter:
    """Fake router that allocates a token and answers business opcodes with JSON."""

    def respond(opcode: int, operation: int, transaction_id: int, data: bytes) -> list[bytes]:
        del operation, data
        if opcode == 1:
            return [business(1, PULL_ACK, transaction_id, b"token-123")]
        if opcode == 3:
            return [business(3, PULL_ACK, transaction_id, b"")]
        body = json_bytes({"error_code": 0, "result": results.get(opcode)})
        return [business(opcode, PULL_ACK, transaction_id, body)]

    return FakeRouter(respond)
