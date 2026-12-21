"""One past run of a scene or an automation."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int, get_str
from ._utils import decode_b64


@dataclass(frozen=True)
class SmartActionRun:
    """When a scene or automation (``target_id``) ran and whether it worked."""

    history_id: str
    target_id: str
    name: str
    timestamp: int
    success: bool

    @classmethod
    def from_api(cls, data: JsonObject, prefix: str) -> SmartActionRun:
        """Build ``SmartActionRun`` from a history entry whose keys start with ``prefix``.

        ``prefix`` is ``scene`` or ``task``.
        """
        return cls(
            history_id=get_str(data, "history_id"),
            target_id=get_str(data, f"{prefix}_id"),
            name=decode_b64(get_str(data, f"{prefix}_name")),
            timestamp=get_int(data, f"{prefix}_time"),
            success=get_bool(data, "is_success"),
        )
