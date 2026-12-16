"""A fake TMP request sender that records calls and returns canned results."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping

    from tplink_deco_api._json import JsonValue


class RecordingSender:
    """Return ``results[opcode]`` (or ``default``) and remember every call."""

    def __init__(
        self, results: Mapping[int, JsonValue] | None = None, default: JsonValue = None
    ) -> None:
        self.calls: list[tuple[int, Mapping[str, JsonValue] | None]] = []
        self._results = dict(results or {})
        self._default = default

    def __call__(self, opcode: int, params: Mapping[str, JsonValue] | None = None) -> JsonValue:
        self.calls.append((opcode, params))
        return self._results.get(opcode, self._default)
