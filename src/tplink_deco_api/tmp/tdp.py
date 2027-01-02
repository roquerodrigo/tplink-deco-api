"""TDP discovery: ask a Deco over UDP how to reach its TMP service."""

from __future__ import annotations

import json
import logging
import os
import socket
import struct
import zlib

from .._json import get_int, get_object, loads
from ..exceptions import TransportError
from ..models.tdp_device import TdpDevice

log: logging.Logger = logging.getLogger("tplink_deco_api.tdp")

TDP_PORT = 20002

_HEADER = struct.Struct(">BBHHBBII")
_CRC_PLACEHOLDER = 0x5A6B7C8D
_VERSION = 2
_OPCODE_DISCOVER = 1
_FLAG_UNICAST_REQUEST = 0x21
_SERIAL_LIMIT = 0x10000000
_MAX_DATAGRAM = 65535


def build_probe(serial: int) -> bytes:
    """Build the unicast mesh discovery probe the app sends, with its CRC-32."""
    header = _HEADER.pack(
        _VERSION, 0, _OPCODE_DISCOVER, 0, _FLAG_UNICAST_REQUEST, 0, serial, _CRC_PLACEHOLDER
    )
    return header[:12] + struct.pack(">I", zlib.crc32(header))


def parse_reply(datagram: bytes) -> TdpDevice:
    """Parse a TDP discovery reply into a :class:`~tplink_deco_api.TdpDevice`."""
    if len(datagram) <= _HEADER.size:
        message = "Failed to parse TDP reply: datagram too short"
        raise TransportError(message)
    try:
        payload = loads(datagram[_HEADER.size :])
    except (ValueError, json.JSONDecodeError) as exc:
        message = "Failed to parse TDP reply: payload is not a JSON object"
        raise TransportError(message) from exc
    error_code = get_int(payload, "error_code")
    if error_code:
        message = f"Failed to parse TDP reply: error_code={error_code}"
        raise TransportError(message)
    return TdpDevice.from_api(get_object(payload, "result"))


def discover(host: str, timeout: float) -> TdpDevice:
    """Send one discovery probe to ``host`` and return its answer."""
    serial = int.from_bytes(os.urandom(4)) % _SERIAL_LIMIT
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(timeout)
        try:
            sock.sendto(build_probe(serial), (host, TDP_PORT))
            datagram, _ = sock.recvfrom(_MAX_DATAGRAM)
        except OSError as exc:
            message = f"Failed to discover {host} over TDP: {exc!r}"
            raise TransportError(message) from exc
    log.debug("TDP reply from %s (%d bytes)", host, len(datagram))
    return parse_reply(datagram)
