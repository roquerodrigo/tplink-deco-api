"""Unit tests for the TMP v1 framing and the AppBusiness v2 packets."""

from __future__ import annotations

import struct

import pytest

from tests._tmp_wire import FakeRouter, business, gzipped, tmp_data
from tplink_deco_api.exceptions import TransportError
from tplink_deco_api.tmp.business import BusinessPacket
from tplink_deco_api.tmp.framing import (
    BYE_PACKET,
    HELLO_PACKET,
    encode_data_packet,
    read_packet,
)


def _stream(data: bytes) -> FakeRouter:
    router = FakeRouter(lambda *_: [])
    router._incoming += data
    return router


def test_hello_and_bye_are_four_byte_headers() -> None:
    assert bytes.fromhex("01010400") == HELLO_PACKET
    assert bytes.fromhex("01010600") == BYE_PACKET


def test_encode_data_packet_matches_the_worked_example() -> None:
    payload = bytes.fromhex("0102424f02000001eb0b35a10000002000000000") + (
        b'{"config_version":1734220800000}'
    )
    packet = encode_data_packet(2, payload)
    assert packet[:16] == bytes.fromhex("01010500003400000000000291dd3351")
    assert packet[16:] == payload


def test_encode_data_packet_equals_reference_builder() -> None:
    assert encode_data_packet(7, b"abc") == tmp_data(7, b"abc")


def test_read_packet_parses_data() -> None:
    packet = read_packet(_stream(tmp_data(9, b"hello")))
    assert (packet.packet_type, packet.serial, packet.payload) == (5, 9, b"hello")


def test_read_packet_parses_header_only_bye_with_reason() -> None:
    packet = read_packet(_stream(bytes.fromhex("01010610")))
    assert packet.packet_type == 6
    assert packet.reason == 0x10
    assert packet.payload == b""


def test_read_packet_gunzips_flagged_payload() -> None:
    packet = read_packet(_stream(tmp_data(1, gzipped(b"plain"), flags=1)))
    assert packet.payload == b"plain"


def test_read_packet_rejects_bad_checksum() -> None:
    raw = bytearray(tmp_data(1, b"x"))
    raw[-1] ^= 0xFF
    with pytest.raises(TransportError, match="checksum"):
        read_packet(_stream(bytes(raw)))


def test_read_packet_rejects_unknown_version() -> None:
    with pytest.raises(TransportError, match="version"):
        read_packet(_stream(bytes.fromhex("01000400")))


def test_read_packet_rejects_unknown_type() -> None:
    with pytest.raises(TransportError, match="type"):
        read_packet(_stream(bytes.fromhex("01010900")))


def test_read_packet_reports_router_error_byte() -> None:
    with pytest.raises(TransportError, match="error 5"):
        read_packet(_stream(tmp_data(1, b"", error=5)))


def test_read_packet_raises_when_stream_closes() -> None:
    with pytest.raises(TransportError, match="closed"):
        read_packet(_EmptyStream())


class _EmptyStream:
    def sendall(self, data: bytes) -> None:
        del data

    def recv(self, size: int) -> bytes:
        del size
        return b""

    def close(self) -> None:
        return


def test_business_packet_round_trip() -> None:
    raw = business(0x424F, 5, 3, b'{"a":1}')
    packet = BusinessPacket.decode(raw)
    assert packet.opcode == 0x424F
    assert packet.operation == 5
    assert packet.transaction_id == 3
    assert packet.total_length == 7
    assert packet.data == b'{"a":1}'
    assert packet.encode() == raw


def test_business_packet_compression_flag() -> None:
    packet = BusinessPacket.decode(business(1, 5 | 0x08, 0, b"x"))
    assert packet.is_compressed is True
    assert packet.kind == 5


def test_business_packet_rejects_wrong_type_or_version() -> None:
    raw = bytearray(business(1, 5, 0, b""))
    raw[1] = 1
    with pytest.raises(TransportError, match="business"):
        BusinessPacket.decode(bytes(raw))


def test_business_packet_rejects_short_payload() -> None:
    with pytest.raises(TransportError, match="business"):
        BusinessPacket.decode(b"\x01\x02\x00")


def test_business_header_layout() -> None:
    packet = BusinessPacket(
        opcode=0x4001,
        operation=2,
        error=0,
        transaction_id=0xFFFF,
        checksum=0xDEADBEEF,
        total_length=10,
        offset=4,
        data=b"",
    )
    assert packet.encode() == struct.pack(
        ">BBHBBHIII", 1, 2, 0x4001, 2, 0, 0xFFFF, 0xDEADBEEF, 10, 4
    )
