"""Result of the Deco app's "network quality" scan, the optimization most firmwares offer."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .._json import JsonObject, get_str
from .anti_interference import objects

if TYPE_CHECKING:
    from collections.abc import Mapping

_BUSY: frozenset[str] = frozenset({"scanning", "waiting", "checking"})
_OPTIMIZABLE = "optimizable"
_CHANNEL_QUALITY = "channel_quality"


@dataclass(frozen=True)
class NetworkQuality:
    """State of the network-quality scan and the verdict of each check.

    ``state`` is ``idle``, ``scanning``, ``waiting`` or ``abort``. ``checks``
    maps a check (``channel_quality``) to ``optimal``, ``optimizable``,
    ``optimizing``, ``checking``, ``waiting``, ``abort`` or ``unknown``.
    """

    state: str
    checks: Mapping[str, str]

    @property
    def is_scanning(self) -> bool:
        """Whether the scan is still running or any check has not finished yet."""
        return self.state in _BUSY or any(check in _BUSY for check in self.checks.values())

    @property
    def channel_quality(self) -> str | None:
        """Verdict on the Wi-Fi channels, or ``None`` before any scan finished."""
        return self.checks.get(_CHANNEL_QUALITY)

    @property
    def can_optimize(self) -> bool:
        """Whether the router found better channels to move to."""
        return self.channel_quality == _OPTIMIZABLE

    @classmethod
    def from_api(cls, data: JsonObject) -> NetworkQuality:
        """Build ``NetworkQuality`` from the ``network_quality`` object."""
        checks = {
            get_str(item, "type"): get_str(item, "state")
            for item in objects(data.get("detail"))
            if get_str(item, "type")
        }
        return cls(state=get_str(data, "state"), checks=checks)
