"""A room ("space") that groups smart-home devices."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_str
from ._utils import decode_b64


@dataclass(frozen=True)
class Space:
    """A space's id, name and whether it is the default one."""

    space_id: str
    name: str
    is_default: bool

    @classmethod
    def from_api(cls, data: JsonObject) -> Space:
        """Build ``Space`` from a router payload (the name is base64)."""
        return cls(
            space_id=get_str(data, "space_id"),
            name=decode_b64(get_str(data, "name")),
            is_default=get_bool(data, "is_default"),
        )
