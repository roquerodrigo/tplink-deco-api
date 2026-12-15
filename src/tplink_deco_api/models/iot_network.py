"""The separate Wi-Fi network for smart-home devices."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_object

_BANDS = {"band2_4": "band2_4", "band5": "band5_1", "band5_2": "band5_2", "band6": "band6"}


@dataclass(frozen=True)
class IotNetwork:
    """Which bands broadcast the IoT network; ``None`` when the model lacks the band."""

    band2_4: bool | None
    band5: bool | None
    band5_2: bool | None
    band6: bool | None

    @property
    def enabled(self) -> bool:
        """Return whether any band broadcasts the IoT network."""
        return any((self.band2_4, self.band5, self.band5_2, self.band6))

    @classmethod
    def from_api(cls, data: JsonObject) -> IotNetwork:
        """Build ``IotNetwork`` from the router's wireless settings."""

        def flag(key: str) -> bool | None:
            iot = get_object(get_object(data, key), "iot")
            value = iot.get("enable")
            return value if isinstance(value, bool) else None

        return cls(
            band2_4=flag(_BANDS["band2_4"]),
            band5=flag(_BANDS["band5"]),
            band5_2=flag(_BANDS["band5_2"]),
            band6=flag(_BANDS["band6"]),
        )
