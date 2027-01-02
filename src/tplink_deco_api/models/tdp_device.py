"""Deco node identity announced over TDP, the app's UDP discovery protocol."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_str

DEFAULT_TMP_PORT = 20001


@dataclass(frozen=True)
class TdpDevice:
    """What a Deco says about itself when the app looks for it on the LAN.

    ``need_account_digest`` tells how the SSH login of the TMP channel spells
    the account: the SHA-1 of the e-mail when true, the e-mail itself when false.
    """

    ip: str
    mac: str
    model: str
    hardware_version: str
    role: str
    tmp_port: int
    need_account_digest: bool
    factory_default: bool

    @classmethod
    def from_api(cls, data: JsonObject) -> TdpDevice:
        """Build ``TdpDevice`` from the ``result`` of a TDP discovery reply."""
        ports = data.get("tmp_port")
        port = DEFAULT_TMP_PORT
        if isinstance(ports, list) and ports and isinstance(ports[0], int):
            port = ports[0]
        return cls(
            ip=get_str(data, "ip"),
            mac=get_str(data, "mac"),
            model=get_str(data, "device_model"),
            hardware_version=get_str(data, "hardware_version"),
            role=get_str(data, "role"),
            tmp_port=port,
            need_account_digest=get_bool(data, "need_account_digest"),
            factory_default=get_bool(data, "factory_default"),
        )
