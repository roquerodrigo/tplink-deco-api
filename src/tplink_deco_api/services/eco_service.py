"""LEDs, eco mode and Wi-Fi schedule, which the app sets over TMP."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from ..models.eco_mode import EcoMode
from ..models.led_settings import LedSettings
from ..models.wifi_schedule import WifiSchedule
from ._tmp import as_object, present, require_choice, require_fields, require_minute

if TYPE_CHECKING:
    from .._json import JsonValue
    from ._tmp import TmpRequestSender

type PowerType = Literal["normal_power", "low_power", "super_low_power", "auto_power"]
type ScheduleMode = Literal["all_day", "custom"]

OPCODE_LED_GET = 0x401A
OPCODE_LED_SET = 0x401B
OPCODE_ECO_MODE_GET = 0x43C0
OPCODE_ECO_MODE_SET = 0x43C1
OPCODE_WIFI_SCHEDULE_GET = 0x43C2
OPCODE_WIFI_SCHEDULE_SET = 0x43C3

_POWER_TYPES: frozenset[str] = frozenset(
    {"normal_power", "low_power", "super_low_power", "auto_power"}
)
_SCHEDULE_MODES: frozenset[str] = frozenset({"all_day", "custom"})


class EcoService:
    """Read and change the LEDs, eco mode and Wi-Fi schedule.

    Times are minutes after midnight (0-1439). Setters send only the fields
    given; the router keeps the rest.
    """

    def __init__(self, send: TmpRequestSender) -> None:
        self._send = send

    def get_led(self) -> LedSettings:
        """Return the LED switch and night mode."""
        return LedSettings.from_api(as_object(self._send(OPCODE_LED_GET, None)))

    def set_led(
        self,
        *,
        enabled: bool | None = None,
        night_mode: bool | None = None,
        night_start: int | None = None,
        night_end: int | None = None,
    ) -> None:
        """Turn the LEDs on or off and/or set the night window that dims them."""
        action = "set LED"
        require_minute(night_start, action)
        require_minute(night_end, action)
        params = present(
            enable=enabled, enable_night_mode=night_mode, time_begin=night_start, time_end=night_end
        )
        require_fields(params, action)
        self._send(OPCODE_LED_SET, params)

    def get_eco_mode(self) -> EcoMode:
        """Return the eco-mode settings and savings counters."""
        return EcoMode.from_api(as_object(self._send(OPCODE_ECO_MODE_GET, None)))

    def set_eco_mode(
        self,
        *,
        enabled: bool | None = None,
        power_type: PowerType | None = None,
        schedule_mode: ScheduleMode | None = None,
        start: int | None = None,
        end: int | None = None,
    ) -> None:
        """Turn eco mode on or off and/or change its power level and schedule."""
        action = "set eco mode"
        if power_type is not None:
            require_choice(power_type, _POWER_TYPES, action, "power type")
        if schedule_mode is not None:
            require_choice(schedule_mode, _SCHEDULE_MODES, action, "schedule mode")
        require_minute(start, action)
        require_minute(end, action)
        power = present(
            type=power_type, schedule_mode=schedule_mode, time_begin=start, time_end=end
        )
        params: dict[str, JsonValue] = present(enable=enabled)
        if power:
            params["power_mode"] = power
        require_fields(params, action)
        self._send(OPCODE_ECO_MODE_SET, params)

    def get_wifi_schedule(self) -> WifiSchedule:
        """Return when Wi-Fi switches off."""
        return WifiSchedule.from_api(as_object(self._send(OPCODE_WIFI_SCHEDULE_GET, None)))

    def set_wifi_schedule(
        self,
        *,
        enabled: bool | None = None,
        start: int | None = None,
        end: int | None = None,
        include_band2_4: bool | None = None,
    ) -> None:
        """Turn the Wi-Fi schedule on or off and/or change its window."""
        action = "set Wi-Fi schedule"
        require_minute(start, action)
        require_minute(end, action)
        params = present(
            enable=enabled, time_begin=start, time_end=end, enable_band2_4=include_band2_4
        )
        require_fields(params, action)
        self._send(OPCODE_WIFI_SCHEDULE_SET, params)
