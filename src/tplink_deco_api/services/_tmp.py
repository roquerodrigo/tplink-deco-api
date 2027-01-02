"""Helpers shared by the services that talk TMP through ``DecoAppClient``."""

from __future__ import annotations

from collections.abc import Callable, Mapping

from .._json import JsonObject, JsonValue
from ..models.anti_interference import objects

type TmpRequestSender = Callable[[int, Mapping[str, JsonValue] | None], JsonValue]

_MINUTES_PER_DAY = 24 * 60


def as_object(value: JsonValue) -> JsonObject:
    """Return ``value`` if it is a JSON object, else an empty one."""
    return value if isinstance(value, Mapping) else {}


def as_objects(value: JsonValue) -> list[JsonObject]:
    """Return the JSON objects of a list value, dropping anything else."""
    return objects(value)


def present(**fields: JsonValue) -> dict[str, JsonValue]:
    """Return the keyword arguments that are not ``None``, keeping their order."""
    return {key: value for key, value in fields.items() if value is not None}


def require_fields(params: Mapping[str, JsonValue], action: str) -> None:
    """Raise ``ValueError`` when a partial update would send nothing."""
    if not params:
        message = f"Failed to {action}: pass at least one setting"
        raise ValueError(message)


def require_choice(value: str, choices: frozenset[str], action: str, what: str) -> None:
    """Raise ``ValueError`` when ``value`` is not one of ``choices``."""
    if value not in choices:
        message = f"Failed to {action}: unknown {what} {value!r}, expected one of {sorted(choices)}"
        raise ValueError(message)


def require_minute(value: int | None, action: str) -> None:
    """Raise ``ValueError`` unless ``value`` is ``None`` or a minute of the day."""
    if value is not None and not 0 <= value < _MINUTES_PER_DAY:
        message = f"Failed to {action}: times are minutes after midnight (0-1439), got {value}"
        raise ValueError(message)
