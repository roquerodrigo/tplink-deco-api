"""Clients each antivirus protection leaves alone."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_object, get_str
from ._utils import normalize_mac
from .anti_interference import objects


@dataclass(frozen=True)
class AntivirusAllowList:
    """MACs exempted from each protection."""

    web_protection: tuple[str, ...]
    iot_protection: tuple[str, ...]
    intrusion_prevention: tuple[str, ...]

    @classmethod
    def from_api(cls, data: JsonObject) -> AntivirusAllowList:
        """Build ``AntivirusAllowList`` from the router's ``white_list`` object."""
        lists = get_object(data, "white_list")

        def macs(key: str) -> tuple[str, ...]:
            return tuple(normalize_mac(get_str(item, "mac")) for item in objects(lists.get(key)))

        return cls(
            web_protection=macs("web_protection"),
            iot_protection=macs("iot_protection"),
            intrusion_prevention=macs("intrusion_prevention"),
        )
