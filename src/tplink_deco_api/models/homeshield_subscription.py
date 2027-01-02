"""HomeShield subscription state."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int


@dataclass(frozen=True)
class HomeShieldSubscription:
    """When the HomeShield subscription ends (Unix time) and whether it has."""

    expires: int
    expired: bool
    paid_firmware: bool

    @classmethod
    def from_api(cls, data: JsonObject) -> HomeShieldSubscription:
        """Build ``HomeShieldSubscription`` from a router payload."""
        return cls(
            expires=get_int(data, "expired_timestamp"),
            expired=get_bool(data, "is_expired"),
            paid_firmware=get_bool(data, "has_pay_firmware"),
        )
