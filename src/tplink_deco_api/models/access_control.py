"""Who may join the network: block list or allow list."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_bool, get_str


@dataclass(frozen=True)
class AccessControl:
    """Access-control mode (``block_list`` or ``white_list``) and its options.

    With ``white_list`` only the clients of the allow list may join.
    ``guest_network_access`` says whether the guest network is exempt and
    ``new_device_notify`` whether the app is told about new devices.
    """

    mode: str
    guest_network_access: bool
    new_device_notify: bool

    @classmethod
    def from_api(cls, data: JsonObject) -> AccessControl:
        """Build ``AccessControl`` from a router payload."""
        return cls(
            mode=get_str(data, "access_control_mode"),
            guest_network_access=get_bool(data, "guest_network_access"),
            new_device_notify=get_bool(data, "new_device_notify"),
        )
