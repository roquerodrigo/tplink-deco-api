"""AppBusiness v2 packets carried inside TMP DATA packets."""

from __future__ import annotations

import struct
from dataclasses import dataclass

from ..exceptions import TransportError

PUSH = 2
PUSH_ACK = 3
PULL = 4
PULL_ACK = 5
FLAG_GZIP = 0x08
FRAGMENT_SIZE = 8156

_TYPE = 1
_VERSION = 2
_HEADER = struct.Struct(">BBHBBHIII")
_KIND_MASK = 0x07


@dataclass(frozen=True)
class BusinessPacket:
    """One v2 packet: opcode, transfer step and one fragment of the request or reply body."""

    opcode: int
    operation: int
    error: int
    transaction_id: int
    checksum: int
    total_length: int
    offset: int
    data: bytes

    @property
    def kind(self) -> int:
        """Transfer step (``PUSH``, ``PUSH_ACK``, ``PULL`` or ``PULL_ACK``) without flags."""
        return self.operation & _KIND_MASK

    @property
    def is_compressed(self) -> bool:
        """Whether the whole body this fragment belongs to is gzip-compressed."""
        return bool(self.operation & FLAG_GZIP)

    def encode(self) -> bytes:
        """Serialize header and fragment data."""
        header = _HEADER.pack(
            _TYPE,
            _VERSION,
            self.opcode,
            self.operation,
            self.error,
            self.transaction_id,
            self.checksum,
            self.total_length,
            self.offset,
        )
        return header + self.data

    @classmethod
    def decode(cls, payload: bytes) -> BusinessPacket:
        """Parse a v2 packet from a TMP DATA payload."""
        if len(payload) < _HEADER.size:
            message = "Failed to read business packet: payload too short"
            raise TransportError(message)
        fields = _HEADER.unpack(payload[: _HEADER.size])
        if fields[:2] != (_TYPE, _VERSION):
            message = f"Failed to read business packet: type/version {fields[0]}.{fields[1]}"
            raise TransportError(message)
        return cls(
            opcode=fields[2],
            operation=fields[3],
            error=fields[4],
            transaction_id=fields[5],
            checksum=fields[6],
            total_length=fields[7],
            offset=fields[8],
            data=payload[_HEADER.size :],
        )
