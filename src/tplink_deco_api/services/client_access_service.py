"""Client features the app reads and changes over TMP and the web API lacks."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from ..models._utils import encode_b64
from ..models.access_control import AccessControl
from ..models.allow_list import AllowList
from ..models.app_message import AppMessage
from ..models.client_link import ClientLink
from ..models.client_speed import ClientSpeed
from ..models.dhcp_lease import DhcpLease
from ..models.named_client import NamedClient
from ._request import require_mac
from ._tmp import as_object, as_objects, present, require_choice, require_fields

if TYPE_CHECKING:
    from .._json import JsonObject, JsonValue
    from ._tmp import TmpRequestSender

type AccessControlMode = Literal["block_list", "white_list"]

OPCODE_CLIENT_LIST = 0x4012
OPCODE_CLIENT_SET = 0x4013
OPCODE_CLIENT_SPEEDS = 0x4014
OPCODE_CLIENT_SPEED = 0x4015
OPCODE_MESSAGES = 0x4028
OPCODE_IPV6_CLIENTS = 0x4234
OPCODE_DHCP_LEASES = 0x423D
OPCODE_ACCESS_CONTROL_GET = 0x4401
OPCODE_ACCESS_CONTROL_SET = 0x4402
OPCODE_ALLOW_LIST_GET = 0x4403
OPCODE_ALLOW_LIST_ADD = 0x4404
OPCODE_ALLOW_LIST_REMOVE = 0x4405

_MODES: frozenset[str] = frozenset({"block_list", "white_list"})


class ClientAccessService:
    """Client speeds, access control, the allow list, leases and notifications.

    Listing, renaming and blocking clients is on the web API
    (``DecoClient.clients``); this service covers the rest.
    """

    def __init__(self, send: TmpRequestSender) -> None:
        self._send = send

    def get_client_links(self) -> tuple[ClientLink, ...]:
        """Return the Deco unit each online client is attached to, with its signal."""
        result = as_object(self._send(OPCODE_CLIENT_LIST, None))
        links = (ClientLink.from_api(item) for item in as_objects(result.get("client_list")))
        return tuple(link for link in links if link is not None)

    def set_preferred_deco(self, mac: str, device_id: str | None) -> None:
        """Pin a client to a Deco unit (``Device.device_id``), or ``None`` to let the router choose.

        The app sends the client's whole entry back with only its link
        priority changed, so this reads the entry first and does the same.
        """
        entry = self._client_entry(mac, "set preferred Deco")
        priority: dict[str, JsonValue] = {
            key: value
            for key, value in as_object(entry.get("link_priority")).items()
            if key != "device_id"
        }
        priority["device_auto"] = device_id is None
        if device_id is not None:
            priority["device_id"] = device_id
        self._send(OPCODE_CLIENT_SET, {"client_list": [{**entry, "link_priority": priority}]})

    def set_client_mesh(self, mac: str, *, enabled: bool) -> None:
        """Let a client roam between Deco units, or keep it on the one it joined.

        Sent like :meth:`set_preferred_deco`: the client's entry with only
        ``client_mesh`` changed.
        """
        entry = self._client_entry(mac, "set client mesh")
        self._send(OPCODE_CLIENT_SET, {"client_list": [{**entry, "client_mesh": enabled}]})

    def set_client_name(self, mac: str, name: str) -> None:
        """Rename a client on the router, as the Deco app and web page show it.

        Sent like :meth:`set_preferred_deco`: the client's entry with only its
        name changed, which the router keeps in base64.
        """
        clean = name.strip()
        if not clean:
            message = "Failed to set client name: the name is empty"
            raise ValueError(message)
        entry = self._client_entry(mac, "set client name")
        self._send(OPCODE_CLIENT_SET, {"client_list": [{**entry, "name": encode_b64(clean)}]})

    def _client_entry(self, mac: str, action: str) -> JsonObject:
        """Return the router's own entry for ``mac``, as the app edits it."""
        router_mac = require_mac(mac)
        result = as_object(self._send(OPCODE_CLIENT_LIST, None))
        entry = next(
            (
                item
                for item in as_objects(result.get("client_list"))
                if item.get("mac") == router_mac
            ),
            None,
        )
        if entry is None:
            message = f"Failed to {action}: no client {mac} on the router"
            raise ValueError(message)
        return entry

    def get_client_speeds(self) -> tuple[ClientSpeed, ...]:
        """Return the current speed of every online client."""
        result = as_object(self._send(OPCODE_CLIENT_SPEEDS, None))
        return tuple(
            ClientSpeed.from_api(item) for item in as_objects(result.get("client_list_speed"))
        )

    def get_client_speed(self, mac: str) -> ClientSpeed:
        """Return the current speed of one client."""
        result = self._send(OPCODE_CLIENT_SPEED, {"mac": require_mac(mac)})
        return ClientSpeed.from_api(as_object(result))

    def get_access_control(self) -> AccessControl:
        """Return the access-control mode and options."""
        return AccessControl.from_api(as_object(self._send(OPCODE_ACCESS_CONTROL_GET, None)))

    def set_access_control(
        self,
        *,
        mode: AccessControlMode | None = None,
        guest_network_access: bool | None = None,
        new_device_notify: bool | None = None,
    ) -> None:
        """Switch between block list and allow list and/or change the options.

        With ``white_list`` only allow-listed clients may join: add yours to
        the allow list first.
        """
        action = "set access control"
        if mode is not None:
            require_choice(mode, _MODES, action, "mode")
        params = present(
            access_control_mode=mode,
            guest_network_access=guest_network_access,
            new_device_notify=new_device_notify,
        )
        require_fields(params, action)
        self._send(OPCODE_ACCESS_CONTROL_SET, params)

    def get_allow_list(self) -> AllowList:
        """Return the clients allowed in ``white_list`` mode."""
        return AllowList.from_api(as_object(self._send(OPCODE_ALLOW_LIST_GET, None)))

    def allow_client(self, mac: str, name: str, client_type: str) -> None:
        """Add a client to the allow list; ``name`` and ``client_type`` label it."""
        entry = {"mac": require_mac(mac), "name": encode_b64(name), "client_type": client_type}
        self._send(OPCODE_ALLOW_LIST_ADD, {"client_list": [entry]})

    def disallow_client(self, mac: str) -> None:
        """Remove a client from the allow list."""
        self._send(OPCODE_ALLOW_LIST_REMOVE, {"client_list": [require_mac(mac)]})

    def get_ipv6_clients(self) -> tuple[NamedClient, ...]:
        """Return the clients with an IPv6 address."""
        result = as_object(self._send(OPCODE_IPV6_CLIENTS, None))
        return tuple(NamedClient.from_api(item) for item in as_objects(result.get("client_list")))

    def get_dhcp_leases(self) -> tuple[DhcpLease, ...]:
        """Return the addresses the DHCP server has handed out."""
        result = as_object(self._send(OPCODE_DHCP_LEASES, None))
        return tuple(DhcpLease.from_api(item) for item in as_objects(result.get("client_lease")))

    def get_messages(self) -> tuple[AppMessage, ...]:
        """Return the notifications the router keeps for the app."""
        result = as_object(self._send(OPCODE_MESSAGES, None))
        return tuple(AppMessage.from_api(item) for item in as_objects(result.get("message_list")))
