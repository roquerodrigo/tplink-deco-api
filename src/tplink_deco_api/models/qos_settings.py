"""QoS mode and per-category priorities."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .._json import JsonObject, get_object, get_str

if TYPE_CHECKING:
    from collections.abc import Mapping


@dataclass(frozen=True)
class QosSettings:
    """QoS ``mode`` (``fair``, ``game``, ``media``, …, ``custom``) and priorities.

    ``priorities`` maps a category (``surf``, ``game``, ``download``, …) to
    ``restrictive``, ``normal`` or ``prior``; the router uses it in
    ``custom`` mode.
    """

    mode: str
    priorities: Mapping[str, str]

    @classmethod
    def from_api(cls, data: JsonObject) -> QosSettings:
        """Build ``QosSettings`` from a router payload."""
        detail = get_object(data, "custom_detail")
        return cls(
            mode=get_str(data, "qos_mode"),
            priorities={key: value for key, value in detail.items() if isinstance(value, str)},
        )
