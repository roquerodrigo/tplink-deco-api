"""Eco mode: lower transmit power on a schedule."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_int, get_object, get_str


@dataclass(frozen=True)
class EcoMode:
    """Eco-mode settings and how long each saving has been active.

    ``power_type`` is ``normal_power``, ``low_power``, ``super_low_power`` or
    ``auto_power``; ``schedule_mode`` is ``all_day`` or ``custom``, with
    ``start``/``end`` in minutes after midnight. The ``*_minutes`` counters
    are the time each saving has run, as the router reports it.
    """

    enabled: bool
    configured: bool
    power_type: str
    schedule_mode: str
    start: int
    end: int
    eco_mode_minutes: int
    led_control_minutes: int
    wifi_schedule_minutes: int

    @classmethod
    def from_api(cls, data: JsonObject) -> EcoMode:
        """Build ``EcoMode`` from a router payload."""
        power = get_object(data, "power_mode")
        duration = get_object(data, "duration")
        return cls(
            enabled=get_bool(data, "enable"),
            configured=get_bool(data, "has_set_eco_mode"),
            power_type=get_str(power, "type"),
            schedule_mode=get_str(power, "schedule_mode"),
            start=get_int(power, "time_begin"),
            end=get_int(power, "time_end"),
            eco_mode_minutes=get_int(duration, "eco_mode_duration"),
            led_control_minutes=get_int(duration, "led_control_duration"),
            wifi_schedule_minutes=get_int(duration, "wifi_schedule_duration"),
        )
