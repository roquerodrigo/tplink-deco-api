"""A TMP session: token handshake and JSON request/response transactions over a byte stream."""

from __future__ import annotations

import gzip
import json
import logging
import math
import time
import zlib
from typing import TYPE_CHECKING

from .._json import JsonValue, loads
from ..exceptions import ApiError, TransportError
from .business import FRAGMENT_SIZE, PULL, PULL_ACK, PUSH, PUSH_ACK, BusinessPacket
from .framing import (
    BYE_PACKET,
    HELLO_PACKET,
    TYPE_BYE,
    TYPE_HELLO,
    encode_data_packet,
    read_packet,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from .stream import ByteStream

log: logging.Logger = logging.getLogger("tplink_deco_api.tmp")

OPCODE_TOKEN_ALLOC = 0x0001
OPCODE_TOKEN_FREE = 0x0003

_SERIAL_MASK = 0xFFFFFFFF
_TRANSACTION_MASK = 0xFFFF
_FIRST_BUSINESS_ERROR = 2
_LAST_BUSINESS_ERROR = 12
_BUSINESS_ERROR_BASE = -3210
_GENERIC_BUSINESS_ERROR = -3211


class TmpSession:
    """Speaks TMP v1 + AppBusiness v2 to a Deco, one transaction at a time.

    The session token the router allocates is bound to the stream and never
    travels with later requests; it is freed on :meth:`close`.
    """

    def __init__(self, stream: ByteStream, clock: Callable[[], float] = time.time) -> None:
        self._stream = stream
        self._clock = clock
        self._serial = 0
        self._transaction = -1
        self._token: str | None = None
        self._closed = False

    @property
    def token(self) -> str | None:
        """Session token allocated by :meth:`open`, if any."""
        return self._token

    def open(self) -> None:
        """Allocate the session token that business requests require."""
        reply = self._transact(OPCODE_TOKEN_ALLOC, b"")
        self._token = reply.decode(errors="replace")
        log.debug("TMP token allocated (%d bytes)", len(reply))

    def request(self, opcode: int, params: Mapping[str, JsonValue] | None = None) -> JsonValue:
        """Send ``params`` to ``opcode`` and return the reply's ``result``.

        Raises :class:`~tplink_deco_api.ApiError` when the router answers with a
        non-zero ``error_code``.
        """
        if self._token is None or self._closed:
            message = "Failed to send TMP request: session is not open"
            raise TransportError(message)
        envelope: dict[str, JsonValue] = {"config_version": int(self._clock() * 1000)}
        if params is not None:
            envelope["params"] = params
        body = json.dumps(envelope, separators=(",", ":")).encode()
        raw = self._transact(opcode, body)
        try:
            reply = loads(raw)
        except ValueError as exc:
            message = f"Failed to parse TMP reply to opcode {opcode:#06x}: not a JSON object"
            raise TransportError(message) from exc
        error_code = reply.get("error_code", 0)
        if isinstance(error_code, int) and error_code != 0:
            log.debug("TMP opcode %#06x failed: %s", opcode, reply.get("msg"))
            raise ApiError(error_code)
        return reply.get("result")

    def ping(self) -> None:
        """Send a HELLO keepalive and wait for the router to echo it."""
        self._send(HELLO_PACKET)
        while True:
            packet = read_packet(self._stream)
            if packet.packet_type == TYPE_HELLO:
                return
            _raise_if_bye(packet.packet_type, packet.reason)

    def close(self) -> None:
        """Free the token, say BYE and close the stream; safe to call twice."""
        if self._closed:
            return
        self._closed = True
        try:
            if self._token is not None:
                self._free_token(self._token)
            self._send(BYE_PACKET)
        except (TransportError, OSError) as exc:
            log.debug("Ignoring error while closing TMP session: %r", exc)
        finally:
            self._token = None
            self._stream.close()

    def _free_token(self, token: str) -> None:
        # Some firmware (X20 1.4.0) does not implement TOKEN_FREE; BYE still ends the session.
        try:
            self._transact(OPCODE_TOKEN_FREE, token.encode())
        except ApiError as exc:
            log.debug("Router did not free the TMP token: %r", exc)

    def _transact(self, opcode: int, body: bytes) -> bytes:
        self._transaction = (self._transaction + 1) & _TRANSACTION_MASK
        transaction_id = self._transaction
        checksum = zlib.crc32(body) if body else 0
        chunks = [body[i : i + FRAGMENT_SIZE] for i in range(0, len(body), FRAGMENT_SIZE)]
        replies = [
            self._exchange(
                BusinessPacket(
                    opcode=opcode,
                    operation=PUSH,
                    error=0,
                    transaction_id=transaction_id,
                    checksum=checksum,
                    total_length=len(body),
                    offset=index * FRAGMENT_SIZE,
                    data=chunk,
                )
            )
            for index, chunk in enumerate(chunks or [b""])
        ]
        if replies[-1].kind == PULL_ACK:
            first = replies[-1]
        else:
            _expect_kind(replies, PUSH_ACK, opcode)
            first = self._pull(opcode, transaction_id, 0)
        fragments = [first]
        pulls = math.ceil(first.total_length / FRAGMENT_SIZE)
        if len(first.data) < first.total_length:
            fragments += [
                self._pull(opcode, transaction_id, index * FRAGMENT_SIZE)
                for index in range(1, pulls)
            ]
        return _assemble(fragments, opcode)

    def _pull(self, opcode: int, transaction_id: int, offset: int) -> BusinessPacket:
        reply = self._exchange(
            BusinessPacket(
                opcode=opcode,
                operation=PULL,
                error=0,
                transaction_id=transaction_id,
                checksum=0,
                total_length=0,
                offset=offset,
                data=b"",
            )
        )
        _expect_kind([reply], PULL_ACK, opcode)
        return reply

    def _exchange(self, packet: BusinessPacket) -> BusinessPacket:
        self._serial = (self._serial + 1) & _SERIAL_MASK
        serial = self._serial
        self._send(encode_data_packet(serial, packet.encode()))
        while True:
            reply = read_packet(self._stream)
            _raise_if_bye(reply.packet_type, reply.reason)
            if reply.packet_type == TYPE_HELLO or reply.serial != serial:
                continue
            business = BusinessPacket.decode(reply.payload)
            if business.error:
                code = _business_error_code(business.error)
                log.debug(
                    "TMP opcode %#06x failed: business error %d (%d)",
                    packet.opcode,
                    business.error,
                    code,
                )
                raise ApiError(code)
            return business

    def _send(self, data: bytes) -> None:
        try:
            self._stream.sendall(data)
        except OSError as exc:
            message = f"Failed to send TMP packet: {exc!r}"
            raise TransportError(message) from exc


def _raise_if_bye(packet_type: int, reason: int) -> None:
    if packet_type == TYPE_BYE:
        message = f"Failed to read TMP reply: router closed the TMP session: reason {reason}"
        raise TransportError(message)


def _expect_kind(replies: list[BusinessPacket], kind: int, opcode: int) -> None:
    for reply in replies:
        if reply.kind != kind:
            message = (
                f"Failed to call TMP opcode {opcode:#06x}: "
                f"unexpected step {reply.kind}, wanted {kind}"
            )
            raise TransportError(message)


def _assemble(fragments: list[BusinessPacket], opcode: int) -> bytes:
    first = fragments[0]
    data = b"".join(fragment.data for fragment in fragments)
    if first.total_length and zlib.crc32(data) != first.checksum:
        message = f"Failed to read TMP reply to opcode {opcode:#06x}: business checksum mismatch"
        raise TransportError(message)
    if first.is_compressed:
        data = gzip.decompress(data)
    return data


def _business_error_code(error: int) -> int:
    """Map the business header's error byte to the app's error code.

    Bytes 2-12 become -3212 to -3222 and anything else -3211. -3222 is what
    a router answers for an opcode it does not implement.
    """
    if _FIRST_BUSINESS_ERROR <= error <= _LAST_BUSINESS_ERROR:
        return _BUSINESS_ERROR_BASE - error
    return _GENERIC_BUSINESS_ERROR
