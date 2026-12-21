"""The clients allowed to join when access control is ``white_list``."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_int
from .anti_interference import objects
from .named_client import NamedClient


@dataclass(frozen=True)
class AllowList:
    """Allowed clients and how many the router accepts."""

    clients: tuple[NamedClient, ...]
    max_count: int

    @classmethod
    def from_api(cls, data: JsonObject) -> AllowList:
        """Build ``AllowList`` from a router payload."""
        return cls(
            clients=tuple(NamedClient.from_api(item) for item in objects(data.get("client_list"))),
            max_count=get_int(data, "max_count"),
        )
