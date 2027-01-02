"""The user's static routes."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_int, get_str_tuple
from .anti_interference import objects
from .route import Route


@dataclass(frozen=True)
class StaticRoutes:
    """Static routes, how many the router accepts and the interfaces they may use."""

    routes: tuple[Route, ...]
    max_count: int
    interfaces: tuple[str, ...]

    @classmethod
    def from_api(cls, data: JsonObject) -> StaticRoutes:
        """Build ``StaticRoutes`` from a router payload."""
        return cls(
            routes=tuple(Route.from_api(item) for item in objects(data.get("route_static_list"))),
            max_count=get_int(data, "max_count"),
            interfaces=get_str_tuple(data, "interface"),
        )
