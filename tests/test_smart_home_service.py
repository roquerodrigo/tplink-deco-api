"""Unit tests for ``SmartHomeService`` (TMP IoT devices, spaces, scenes, automations)."""

from __future__ import annotations

from tests._recording_sender import RecordingSender
from tplink_deco_api import (
    AutomationTask,
    CameraSecurity,
    IotDevice,
    SmartActionRun,
    SmartHomeService,
    SmartScene,
    Space,
)


def _service(results: dict[int, object] | None = None) -> tuple[SmartHomeService, RecordingSender]:
    sender = RecordingSender(results, default=True)  # type: ignore[arg-type]
    return SmartHomeService(sender), sender


def test_get_iot_devices() -> None:
    service, sender = _service(
        {
            0x4040: {
                "scan_status": "idle",
                "iot_client_list": [
                    {
                        "iot_client_id": "iot-1",
                        "name": "TGFtcA==",
                        "category": "light",
                        "module": "wifi",
                        "inet_status": "online",
                        "space_id": "1",
                        "brand": "TP-Link",
                        "model": "L530",
                        "brief_state": "on",
                    },
                    "junk",
                ],
            }
        }
    )
    assert service.get_iot_devices() == (
        IotDevice(
            iot_client_id="iot-1",
            name="Lamp",
            category="light",
            module="wifi",
            inet_status="online",
            space_id="1",
            brand="TP-Link",
            model="L530",
            brief_state="on",
        ),
    )
    assert sender.calls == [(0x4040, None)]


def test_get_spaces() -> None:
    # Shape of an X20 v3.0 (firmware 1.4.0) answer to opcode 0x4050.
    service, _ = _service(
        {
            0x4050: {
                "space_count_max": 16,
                "space_list": [{"space_id": "1", "name": "aG9tZQ==", "is_default": "true"}],
            }
        }
    )
    assert service.get_spaces() == (Space(space_id="1", name="home", is_default=True),)


def test_scenes_and_run() -> None:
    service, sender = _service(
        {
            0x4070: {
                "scene_list": [
                    {
                        "scene_id": "s1",
                        "scene_name": "TW92aWU=",
                        "scene_type": "manual",
                        "action_list": [{}, {}],
                    }
                ]
            }
        }
    )
    assert service.get_scenes() == (
        SmartScene(scene_id="s1", name="Movie", scene_type="manual", action_count=2),
    )
    service.run_scene("s1")
    assert sender.calls[1] == (0x4071, {"cur_scene": {"scene_id": "s1"}})


def test_get_automations() -> None:
    service, _ = _service(
        {
            0x4080: {
                "task_list": [
                    {
                        "task_id": "t1",
                        "task_name": "TmlnaHQ=",
                        "is_enable": True,
                        "task_mode": "period",
                        "from_time": 1320,
                        "to_time": 420,
                        "repeat_time": 127,
                        "trigger_list": [{}],
                        "action_list": [{}, {}],
                    }
                ]
            }
        }
    )
    assert service.get_automations() == (
        AutomationTask(
            task_id="t1",
            name="Night",
            enabled=True,
            mode="period",
            from_time=1320,
            to_time=420,
            repeat=127,
            trigger_count=1,
            action_count=2,
        ),
    )


def test_histories() -> None:
    service, _ = _service(
        {
            0x4079: {
                "history_list": [
                    {
                        "history_id": "h1",
                        "scene_id": "s1",
                        "scene_name": "TW92aWU=",
                        "scene_time": 100,
                        "is_success": True,
                    }
                ]
            },
            0x408C: {
                "history_list": [
                    {
                        "history_id": "h2",
                        "task_id": "t1",
                        "task_name": "TmlnaHQ=",
                        "task_time": 200,
                        "is_success": False,
                    }
                ]
            },
        }
    )
    assert service.get_scene_history() == (
        SmartActionRun(history_id="h1", target_id="s1", name="Movie", timestamp=100, success=True),
    )
    assert service.get_automation_history() == (
        SmartActionRun(history_id="h2", target_id="t1", name="Night", timestamp=200, success=False),
    )


def test_camera_security() -> None:
    # Shape of an X20 v3.0 answer to opcode 0x43BE.
    service, _ = _service(
        {
            0x43BE: {
                "local_only_mode": {"enable": False, "camera_list": []},
                "home_mode": {
                    "camera_list": ["AA-BB-CC-DD-EE-FF"],
                    "timing_block": {"enable": False},
                    "status": "unblocked",
                    "auto_block": {"enable": True, "trigger_client_list": []},
                    "internet_blocked": False,
                },
            }
        }
    )
    assert service.get_camera_security() == CameraSecurity(
        local_only_enabled=False,
        local_only_cameras=(),
        home_mode_status="unblocked",
        home_mode_internet_blocked=False,
        home_mode_cameras=("AA:BB:CC:DD:EE:FF",),
        auto_block_enabled=True,
        timing_block_enabled=False,
    )


def test_empty_answers() -> None:
    service, _ = _service(dict.fromkeys((16448, 16464, 16496, 16505, 16512, 16524)))
    assert service.get_iot_devices() == ()
    assert service.get_spaces() == ()
    assert service.get_scenes() == ()
    assert service.get_automations() == ()
    assert service.get_scene_history() == ()
    assert service.get_automation_history() == ()
