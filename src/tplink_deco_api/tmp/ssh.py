"""SSH channel to a Deco's TMP server, the way the Deco app opens it."""

from __future__ import annotations

import hashlib
import logging
import socket

import paramiko

from ..exceptions import AuthenticationError, TransportError

log: logging.Logger = logging.getLogger("tplink_deco_api.ssh")

TMP_SERVER = ("127.0.0.1", 20002)
_ORIGIN = ("127.0.0.1", 0)


def ssh_username(email: str, *, digest: bool) -> str:
    """Return the SSH user name for ``email``: its lowercase SHA-1 hex when ``digest``."""
    if digest:
        # The router dictates SHA-1 here; it is an identifier, not a password hash.
        return hashlib.sha1(email.encode()).hexdigest()  # noqa: S324 - protocol-mandated
    return email


class SshStream:
    """A ``direct-tcpip`` channel to the TMP server, closed together with its transport."""

    def __init__(self, transport: paramiko.Transport, channel: paramiko.Channel) -> None:
        self._transport = transport
        self._channel = channel

    def sendall(self, data: bytes) -> None:
        """Write every byte of ``data`` to the channel."""
        try:
            self._channel.sendall(data)
        except OSError as exc:
            message = f"Failed to write to SSH channel: {exc!r}"
            raise TransportError(message) from exc

    def recv(self, size: int) -> bytes:
        """Read up to ``size`` bytes from the channel."""
        try:
            return self._channel.recv(size)
        except TimeoutError as exc:
            message = "Failed to read from SSH channel: timed out"
            raise TransportError(message) from exc
        except OSError as exc:
            message = f"Failed to read from SSH channel: {exc!r}"
            raise TransportError(message) from exc

    def close(self) -> None:
        """Close the channel and the SSH connection."""
        self._channel.close()
        self._transport.close()


def open_ssh_stream(
    host: str, port: int, username: str, password: str, timeout: float
) -> SshStream:
    """Log in over SSH with a password and open a channel to the router's TMP server.

    The router presents a self-generated host key that the Deco app accepts
    without pinning, so no host key is checked here either.
    """
    try:
        sock = socket.create_connection((host, port), timeout)
    except OSError as exc:
        message = f"Failed to open SSH connection to {host}:{port}: {exc!r}"
        raise TransportError(message) from exc
    transport = paramiko.Transport(sock)
    try:
        transport.start_client(timeout=timeout)
        _authenticate(transport, username, password)
        channel = transport.open_channel("direct-tcpip", TMP_SERVER, _ORIGIN, timeout=timeout)
    except AuthenticationError:
        transport.close()
        raise
    except (paramiko.SSHException, OSError) as exc:
        transport.close()
        message = f"Failed to open SSH channel to {host}:{port}: {exc!r}"
        raise TransportError(message) from exc
    channel.settimeout(timeout)
    log.debug("SSH channel to the TMP server of %s open", host)
    return SshStream(transport, channel)


def _authenticate(transport: paramiko.Transport, username: str, password: str) -> None:
    try:
        transport.auth_password(username, password)
    except paramiko.BadAuthenticationType as exc:
        # The router reports lockouts as fake method names (lockedMinute:N, …).
        details = ", ".join(exc.allowed_types)
        message = f"Failed to log in over SSH: router refused the password ({details})"
        raise AuthenticationError(message) from exc
    except paramiko.AuthenticationException as exc:
        message = "Failed to log in over SSH: wrong e-mail or password"
        raise AuthenticationError(message) from exc
