"""HomeShield antivirus protections."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool


@dataclass(frozen=True)
class ProtectionSettings:
    """Which antivirus protections are on."""

    web_protection: bool
    iot_protection: bool
    intrusion_prevention: bool

    @classmethod
    def from_api(cls, data: JsonObject) -> ProtectionSettings:
        """Build ``ProtectionSettings`` from a router payload."""
        return cls(
            web_protection=get_bool(data, "web_protection"),
            iot_protection=get_bool(data, "iot_protection"),
            intrusion_prevention=get_bool(data, "intrusion_prevention"),
        )
