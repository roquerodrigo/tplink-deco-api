"""A smart-home automation: triggers that run actions."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int, get_str
from ._utils import decode_b64
from .anti_interference import objects


@dataclass(frozen=True)
class AutomationTask:
    """An automation's id, name, switch, active window and size.

    ``from_time``/``to_time`` are minutes after midnight for ``period``
    mode; ``repeat`` is the router's weekday bit mask.
    """

    task_id: str
    name: str
    enabled: bool
    mode: str
    from_time: int
    to_time: int
    repeat: int
    trigger_count: int
    action_count: int

    @classmethod
    def from_api(cls, data: JsonObject) -> AutomationTask:
        """Build ``AutomationTask`` from a router payload (the name is base64)."""
        return cls(
            task_id=get_str(data, "task_id"),
            name=decode_b64(get_str(data, "task_name")),
            enabled=get_bool(data, "is_enable"),
            mode=get_str(data, "task_mode"),
            from_time=get_int(data, "from_time"),
            to_time=get_int(data, "to_time"),
            repeat=get_int(data, "repeat_time"),
            trigger_count=len(objects(data.get("trigger_list"))),
            action_count=len(objects(data.get("action_list"))),
        )
