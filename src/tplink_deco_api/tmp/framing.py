"""TMP v1 packets: the framing the Deco app speaks to ``127.0.0.1:20002`` on the router."""

from __future__ import annotations

import gzip
import struct
import zlib
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ..exceptions import TransportError

if TYPE_CHECKING:
    from .stream import ByteStream

TYPE_HELLO = 4
TYPE_DATA = 5
TYPE_BYE = 6

HELLO_PACKET = bytes((1, 1, TYPE_HELLO, 0))
BYE_PACKET = bytes((1, 1, TYPE_BYE, 0))

_VERSION = (1, 1)
_SHORT_HEADER = 4
_DATA_HEADER = struct.Struct(">BBBBHBBII")
_CRC_PLACEHOLDER = 0x5A6B7C8D
_FLAG_GZIP = 0x01
_CRC_OFFSET = 12


@dataclass(frozen=True)
class TmpPacket:
    """One TMP packet read from the router, payload already decompressed."""

    packet_type: int
    reason: int
    serial: int
    payload: bytes


def encode_data_packet(serial: int, payload: bytes) -> bytes:
    """Wrap ``payload`` in a DATA packet whose CRC-32 covers header and payload."""
    header = _DATA_HEADER.pack(
        *_VERSION, TYPE_DATA, 0, len(payload), 0, 0, serial, _CRC_PLACEHOLDER
    )
    return _with_crc(header + payload)


def read_packet(stream: ByteStream) -> TmpPacket:
    """Read one packet, checking version, type, router error byte and CRC."""
    start = read_exact(stream, _SHORT_HEADER)
    if tuple(start[:2]) != _VERSION:
        message = f"Failed to read TMP packet: unsupported version {start[0]}.{start[1]}"
        raise TransportError(message)
    packet_type = start[2]
    if packet_type in {TYPE_HELLO, TYPE_BYE}:
        return TmpPacket(packet_type=packet_type, reason=start[3], serial=0, payload=b"")
    if packet_type != TYPE_DATA:
        message = f"Failed to read TMP packet: unknown type {packet_type}"
        raise TransportError(message)
    rest = read_exact(stream, _DATA_HEADER.size - _SHORT_HEADER)
    _, _, _, _, length, flags, error, serial, checksum = _DATA_HEADER.unpack(start + rest)
    payload = read_exact(stream, length)
    if _crc(start + rest, payload) != checksum:
        message = "Failed to read TMP packet: checksum mismatch"
        raise TransportError(message)
    if error:
        message = f"Failed to read TMP packet: router reported error {error}"
        raise TransportError(message)
    if flags & _FLAG_GZIP:
        payload = gzip.decompress(payload)
    return TmpPacket(packet_type=TYPE_DATA, reason=0, serial=serial, payload=payload)


def read_exact(stream: ByteStream, size: int) -> bytes:
    """Read exactly ``size`` bytes or raise when the router closes the stream."""
    data = bytearray()
    while len(data) < size:
        chunk = stream.recv(size - len(data))
        if not chunk:
            message = "Failed to read TMP packet: connection closed by the router"
            raise TransportError(message)
        data += chunk
    return bytes(data)


def _with_crc(packet: bytes) -> bytes:
    crc = zlib.crc32(packet)
    return packet[:_CRC_OFFSET] + struct.pack(">I", crc) + packet[_CRC_OFFSET + 4 :]


def _crc(header: bytes, payload: bytes) -> int:
    blank = header[:_CRC_OFFSET] + struct.pack(">I", _CRC_PLACEHOLDER)
    return zlib.crc32(blank + payload)
