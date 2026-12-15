"""Radios reserved for the link between Deco units."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .._json import JsonObject


@dataclass(frozen=True)
class DedicatedBackhaul:
    """Whether the second 5 GHz radio and the 6 GHz radio carry only mesh traffic.

    ``None`` means the model has no such radio.
    """

    band5_2: bool | None
    band6: bool | None

    @classmethod
    def from_api(cls, data: JsonObject) -> DedicatedBackhaul:
        """Build ``DedicatedBackhaul`` from a router payload."""
        return cls(band5_2=_flag(data, "enable_5g2"), band6=_flag(data, "enable_6g"))


def _flag(data: JsonObject, key: str) -> bool | None:
    value = data.get(key)
    return value if isinstance(value, bool) else None
