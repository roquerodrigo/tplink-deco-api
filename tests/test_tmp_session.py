"""Unit tests for ``TmpSession`` against a scripted fake router."""

from __future__ import annotations

import json
import zlib

import pytest

from tests._tmp_wire import (
    PULL,
    PULL_ACK,
    PUSH,
    PUSH_ACK,
    FakeRouter,
    business,
    gzipped,
    json_bytes,
    json_router,
    split_tmp,
    tmp_data,
)
from tplink_deco_api.exceptions import ApiError, TransportError
from tplink_deco_api.tmp.session import TmpSession

_NOW = 1734220800.0


def _session(router: FakeRouter) -> TmpSession:
    session = TmpSession(router, clock=lambda: _NOW)
    session.open()
    return session


def test_open_allocates_a_token_with_an_empty_push() -> None:
    router = json_router({})
    session = _session(router)
    assert router.requests[0] == (1, PUSH, 0, b"")
    assert session.token == "token-123"  # noqa: S105 - fake router token, not a secret


def test_request_sends_config_version_and_params() -> None:
    router = json_router({0x4423: {"state": "idle"}})
    session = _session(router)
    result = session.request(0x4423, {"date": "today"})
    assert result == {"state": "idle"}
    opcode, operation, transaction_id, data = router.requests[1]
    assert (opcode, operation, transaction_id) == (0x4423, PUSH, 1)
    assert json.loads(data) == {"config_version": 1734220800000, "params": {"date": "today"}}


def test_request_without_params_sends_only_config_version() -> None:
    router = json_router({0x4250: True})
    session = _session(router)
    assert session.request(0x4250) is True
    assert json.loads(router.requests[1][3]) == {"config_version": 1734220800000}


def test_serials_and_transaction_ids_increase() -> None:
    router = json_router({0x4295: {}})
    session = _session(router)
    session.request(0x4295)
    session.request(0x4295)
    serials = [split_tmp(packet)[1] for packet in router.sent]
    assert serials == [1, 2, 3]
    assert [request[2] for request in router.requests] == [0, 1, 2]


def test_request_raises_api_error_on_non_zero_error_code() -> None:
    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del operation, data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        return [business(opcode, PULL_ACK, tid, json_bytes({"error_code": -40101, "msg": "x"}))]

    session = _session(FakeRouter(respond))
    with pytest.raises(ApiError) as excinfo:
        session.request(0x4422, {"operationType": "scan"})
    assert excinfo.value.error_code == -40101


def test_request_pulls_after_push_ack() -> None:
    body = json_bytes({"error_code": 0, "result": {"ok": 1}})

    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        if operation == PUSH:
            return [business(opcode, PUSH_ACK, tid, b"", total=0)]
        assert operation == PULL
        return [business(opcode, PULL_ACK, tid, body)]

    router = FakeRouter(respond)
    session = _session(router)
    assert session.request(0x4295) == {"ok": 1}
    assert [request[1] for request in router.requests[1:]] == [PUSH, PULL]


def test_request_pulls_every_fragment_of_a_large_reply() -> None:
    body = json_bytes({"error_code": 0, "result": {"blob": "x" * 20000}})
    size = 8156

    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        if operation == PUSH:
            return [business(opcode, PUSH_ACK, tid, b"", total=0)]
        offset = int.from_bytes(router.sent[-1][16 + 16 : 16 + 20])
        chunk = body[offset : offset + size]
        return [
            business(
                opcode,
                PULL_ACK,
                tid,
                chunk,
                total=len(body),
                offset=offset,
                checksum=zlib.crc32(body),
            )
        ]

    router = FakeRouter(respond)
    session = _session(router)
    result = session.request(0x4424, {"date": "today"})
    assert isinstance(result, dict)
    assert result["blob"] == "x" * 20000
    pulls = [request for request in router.requests if request[1] == PULL]
    assert len(pulls) == 3


def test_request_fragments_a_large_push() -> None:
    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        if operation == PUSH:
            return [business(opcode, PUSH_ACK, tid, b"", total=0)]
        return [business(opcode, PULL_ACK, tid, json_bytes({"error_code": 0}))]

    router = FakeRouter(respond)
    session = _session(router)
    session.request(0x4421, {"pad": "y" * 9000})
    pushes = [request for request in router.requests if request[1] == PUSH][1:]
    assert len(pushes) == 2
    assert len(pushes[0][3]) == 8156


def test_request_gunzips_compressed_business_reply() -> None:
    body = json_bytes({"error_code": 0, "result": {"zip": True}})
    packed = gzipped(body)

    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del operation, data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        return [business(opcode, PULL_ACK | 0x08, tid, packed)]

    session = _session(FakeRouter(respond))
    assert session.request(0x4423, {"date": "today"}) == {"zip": True}


def test_request_rejects_reply_with_bad_business_checksum() -> None:
    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del operation, data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        return [business(opcode, PULL_ACK, tid, b"{}", checksum=1)]

    session = _session(FakeRouter(respond))
    with pytest.raises(TransportError, match="checksum"):
        session.request(0x4295)


def test_request_reports_business_error_byte() -> None:
    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del operation, data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        return [business(opcode, PULL_ACK, tid, b"", error=12)]

    session = _session(FakeRouter(respond))
    with pytest.raises(ApiError) as caught:
        session.request(0x4295)
    # The app's code for byte 12: "not supported" on routers without the feature.
    assert caught.value.error_code == -3222


@pytest.mark.parametrize(("byte", "code"), [(2, -3212), (11, -3221), (1, -3211), (40, -3211)])
def test_business_error_bytes_map_to_the_app_codes(byte: int, code: int) -> None:
    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del operation, data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        return [business(opcode, PULL_ACK, tid, b"", error=byte)]

    with pytest.raises(ApiError) as caught:
        _session(FakeRouter(respond)).request(0x4295)
    assert caught.value.error_code == code


def test_session_stays_usable_after_a_business_error() -> None:
    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del operation, data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        if opcode == 0x4295:
            return [business(opcode, PULL_ACK, tid, b"", error=12)]
        return [business(opcode, PULL_ACK, tid, json_bytes({"error_code": 0, "result": 7}))]

    session = _session(FakeRouter(respond))
    with pytest.raises(ApiError):
        session.request(0x4295)
    assert session.request(0x4265) == 7


def test_request_raises_when_router_says_bye() -> None:
    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del operation, data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        return []

    router = FakeRouter(respond)
    session = _session(router)
    router._incoming += bytes.fromhex("01010610")
    with pytest.raises(TransportError, match="closed the TMP session: reason 16"):
        session.request(0x4295)


def test_request_skips_hello_echoes_and_stale_serials() -> None:
    body = json_bytes({"error_code": 0, "result": 1})

    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del operation, data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        return [business(opcode, PULL_ACK, tid, body)]

    router = FakeRouter(respond)
    session = _session(router)
    router._incoming += bytes.fromhex("01010400") + tmp_data(99, b"stale")
    assert session.request(0x4295) == 1


def test_request_requires_open_session() -> None:
    session = TmpSession(json_router({}), clock=lambda: _NOW)
    with pytest.raises(TransportError, match="not open"):
        session.request(0x4295)


def test_ping_sends_hello_and_waits_for_echo() -> None:
    router = json_router({})
    session = _session(router)
    session.ping()
    assert router.sent[-1] == bytes.fromhex("01010400")


def test_close_frees_token_says_bye_and_closes_stream() -> None:
    router = json_router({})
    session = _session(router)
    session.close()
    assert router.requests[-1][0] == 3
    assert router.requests[-1][3] == b"token-123"
    assert router.sent[-1] == bytes.fromhex("01010600")
    assert router.closed is True
    session.close()


def test_close_says_bye_when_the_router_does_not_implement_token_free() -> None:
    # Seen on an X20 v3.0, firmware 1.4.0: TOKEN_FREE answers business error 12.
    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del operation, data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        return [business(opcode, PULL_ACK, tid, b"", error=12)]

    router = FakeRouter(respond)
    session = _session(router)
    session.close()
    assert router.sent[-1] == bytes.fromhex("01010600")
    assert router.closed is True


def test_close_still_closes_stream_when_router_is_gone() -> None:
    router = json_router({})
    session = _session(router)

    def broken(data: bytes) -> None:
        del data
        message = "gone"
        raise OSError(message)

    router.sendall = broken  # type: ignore[method-assign]
    session.close()
    assert router.closed is True


def test_non_json_reply_is_a_transport_error() -> None:
    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del operation, data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        return [business(opcode, PULL_ACK, tid, b"not json")]

    session = _session(FakeRouter(respond))
    with pytest.raises(TransportError, match="JSON"):
        session.request(0x4295)


def test_ping_raises_when_router_says_bye() -> None:
    router = json_router({})
    session = _session(router)
    router._incoming += tmp_data(50, b"ignored") + bytes.fromhex("01010602")
    router.sendall = lambda _data: None  # type: ignore[method-assign]
    with pytest.raises(TransportError, match="reason 2"):
        session.ping()


def test_request_rejects_unexpected_transfer_step() -> None:
    def respond(opcode: int, operation: int, tid: int, data: bytes) -> list[bytes]:
        del operation, data
        if opcode == 1:
            return [business(1, PULL_ACK, tid, b"t")]
        return [business(opcode, PULL, tid, b"")]

    session = _session(FakeRouter(respond))
    with pytest.raises(TransportError, match="unexpected step 4"):
        session.request(0x4295)
