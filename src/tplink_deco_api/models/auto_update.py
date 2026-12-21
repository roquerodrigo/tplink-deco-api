"""Automatic firmware updates and their nightly window."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int


@dataclass(frozen=True)
class AutoUpdate:
    """Whether firmware updates install by themselves, between ``start`` and ``end``.

    Times are minutes after midnight.
    """

    enabled: bool
    start: int
    end: int

    @classmethod
    def from_api(cls, data: JsonObject) -> AutoUpdate:
        """Build ``AutoUpdate`` from a router payload (times may arrive as strings)."""
        return cls(
            enabled=get_bool(data, "enable_auto_update"),
            start=get_int(data, "time_begin"),
            end=get_int(data, "time_end"),
        )
