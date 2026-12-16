"""A one-tap smart-home scene ("shortcut")."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_str
from ._utils import decode_b64
from .anti_interference import objects


@dataclass(frozen=True)
class SmartScene:
    """A scene's id, name, type and how many actions it runs."""

    scene_id: str
    name: str
    scene_type: str
    action_count: int

    @classmethod
    def from_api(cls, data: JsonObject) -> SmartScene:
        """Build ``SmartScene`` from a router payload (the name is base64)."""
        return cls(
            scene_id=get_str(data, "scene_id"),
            name=decode_b64(get_str(data, "scene_name")),
            scene_type=get_str(data, "scene_type"),
            action_count=len(objects(data.get("action_list"))),
        )
