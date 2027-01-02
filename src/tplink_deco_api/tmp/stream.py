"""Byte stream the TMP session reads and writes, whatever carries it."""

from __future__ import annotations

from typing import Protocol


class ByteStream(Protocol):
    """A connected, ordered byte stream such as an SSH ``direct-tcpip`` channel."""

    def sendall(self, data: bytes) -> None:
        """Write every byte of ``data``."""

    def recv(self, size: int) -> bytes:
        """Read up to ``size`` bytes; an empty result means the peer closed."""

    def close(self) -> None:
        """Release the stream."""
