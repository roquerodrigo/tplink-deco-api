"""OFDMA (and MU-MIMO) switch of the Wi-Fi radios."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_str


@dataclass(frozen=True)
class OfdmaSettings:
    """Whether OFDMA is on and which variant: ``ofdma`` or ``ofdma_mumimo``."""

    enabled: bool
    mode: str

    @classmethod
    def from_api(cls, data: JsonObject) -> OfdmaSettings:
        """Build ``OfdmaSettings`` from a router payload."""
        return cls(enabled=get_bool(data, "enable"), mode=get_str(data, "mode"))
