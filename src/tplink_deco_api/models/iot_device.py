"""A smart-home device the mesh manages."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_str
from ._utils import decode_b64


@dataclass(frozen=True)
class IotDevice:
    """An IoT device: its id, name, kind, radio module, state and space."""

    iot_client_id: str
    name: str
    category: str
    module: str
    inet_status: str
    space_id: str
    brand: str
    model: str
    brief_state: str

    @classmethod
    def from_api(cls, data: JsonObject) -> IotDevice:
        """Build ``IotDevice`` from a router payload (the name is base64)."""
        return cls(
            iot_client_id=get_str(data, "iot_client_id"),
            name=decode_b64(get_str(data, "name")),
            category=get_str(data, "category"),
            module=get_str(data, "module"),
            inet_status=get_str(data, "inet_status"),
            space_id=get_str(data, "space_id"),
            brand=get_str(data, "brand"),
            model=get_str(data, "model"),
            brief_state=get_str(data, "brief_state"),
        )
