"""Smart-home devices, spaces, scenes and automations the mesh hosts (TMP)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..models.automation_task import AutomationTask
from ..models.camera_security import CameraSecurity
from ..models.iot_device import IotDevice
from ..models.smart_action_run import SmartActionRun
from ..models.smart_scene import SmartScene
from ..models.space import Space
from ._tmp import as_object, as_objects

if TYPE_CHECKING:
    from .._json import JsonObject
    from ._tmp import TmpRequestSender

OPCODE_IOT_DEVICES = 0x4040
OPCODE_SPACES = 0x4050
OPCODE_SCENES = 0x4070
OPCODE_SCENE_RUN = 0x4071
OPCODE_SCENE_HISTORY = 0x4079
OPCODE_AUTOMATIONS = 0x4080
OPCODE_AUTOMATION_HISTORY = 0x408C
OPCODE_CAMERA_SECURITY = 0x43BE


class SmartHomeService:
    """Read the smart-home set-up and run scenes."""

    def __init__(self, send: TmpRequestSender) -> None:
        self._send = send

    def get_iot_devices(self) -> tuple[IotDevice, ...]:
        """Return the smart-home devices the mesh manages."""
        return tuple(
            IotDevice.from_api(item) for item in self._list(OPCODE_IOT_DEVICES, "iot_client_list")
        )

    def get_spaces(self) -> tuple[Space, ...]:
        """Return the spaces (rooms) devices are grouped in."""
        return tuple(Space.from_api(item) for item in self._list(OPCODE_SPACES, "space_list"))

    def get_scenes(self) -> tuple[SmartScene, ...]:
        """Return the one-tap scenes."""
        return tuple(SmartScene.from_api(item) for item in self._list(OPCODE_SCENES, "scene_list"))

    def run_scene(self, scene_id: str) -> None:
        """Run a scene now."""
        self._send(OPCODE_SCENE_RUN, {"cur_scene": {"scene_id": scene_id}})

    def get_scene_history(self) -> tuple[SmartActionRun, ...]:
        """Return past scene runs."""
        items = self._list(OPCODE_SCENE_HISTORY, "history_list")
        return tuple(SmartActionRun.from_api(item, "scene") for item in items)

    def get_automations(self) -> tuple[AutomationTask, ...]:
        """Return the automations."""
        items = self._list(OPCODE_AUTOMATIONS, "task_list")
        return tuple(AutomationTask.from_api(item) for item in items)

    def get_automation_history(self) -> tuple[SmartActionRun, ...]:
        """Return past automation runs."""
        items = self._list(OPCODE_AUTOMATION_HISTORY, "history_list")
        return tuple(SmartActionRun.from_api(item, "task") for item in items)

    def get_camera_security(self) -> CameraSecurity:
        """Return the camera-security settings."""
        return CameraSecurity.from_api(as_object(self._send(OPCODE_CAMERA_SECURITY, None)))

    def _list(self, opcode: int, key: str) -> list[JsonObject]:
        return as_objects(as_object(self._send(opcode, None)).get(key))
