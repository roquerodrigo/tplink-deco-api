"""A notification the router keeps for the app."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_int, get_object, get_str


@dataclass(frozen=True)
class AppMessage:
    """One notification: ``message_type`` (``auto_update``, …), Unix time and content.

    ``content`` is the raw object, whose fields depend on the type; text
    fields in it are often base64.
    """

    message_id: str
    message_type: str
    timestamp: int
    content: JsonObject

    @classmethod
    def from_api(cls, data: JsonObject) -> AppMessage:
        """Build ``AppMessage`` from a router payload."""
        return cls(
            message_id=get_str(data, "message_id"),
            message_type=get_str(data, "type"),
            timestamp=get_int(data, "timestamp"),
            content=get_object(data, "content"),
        )
