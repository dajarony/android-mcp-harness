"""Regressions for the two flow-session paths that escaped the action ceiling.

Reading a flow's screen (`ui.get_tree` with a `session_id`) was bounded, but its
TimeoutError was never typed. The flow voids a lease only on OPERATION_TIMEOUT,
so the client was told INTERNAL_ERROR and the hung driver stayed leased for the
next action to share with a thread that was still using it.

Closing a session Appium had already ended raised out of the close path, so a
close that did free the emulator was reported as INTERNAL_ERROR.
"""

import time
import unittest
from unittest.mock import patch

from contratos.demo_settings import SettingsDemoConfig
from entradas.mcp.server import seconds_from_env
from logica.servicios.mcp_server.controller import AndroidMcpController
from logica.sesiones.appium import appium_idle_seconds


CONFIG = SettingsDemoConfig(
    "http://127.0.0.1:4723", "emulator-5554", action_timeout_seconds=1
)


class _HungScreenRead:
    """A flow driver whose page source never answers inside the ceiling."""

    @property
    def page_source(self) -> str:
        time.sleep(3)
        return "<hierarchy/>"

    def quit(self) -> None:
        return None


class _AlreadyEndedByAppium:
    """A driver whose session Appium deleted on its own."""

    def quit(self) -> None:
        raise RuntimeError("A session is either terminated or not started")


class FlowScreenReadCeilingTests(unittest.IsolatedAsyncioTestCase):
    async def test_a_hung_flow_screen_read_answers_operation_timeout(self) -> None:
        controller = AndroidMcpController(CONFIG)
        with patch(
            "logica.sesiones.flujo.create_device_driver", return_value=_HungScreenRead()
        ), patch("logica.sesiones.flujo.close_driver"):
            opened = await controller.open_ui_session()
            session_id = opened["data"]["session_id"]
            hung = await controller.get_ui_tree(False, session_id)
            reused = await controller.get_ui_tree(False, session_id)

        self.assertEqual(hung["error"]["code"], "OPERATION_TIMEOUT")
        self.assertIn("ANDROID_MCP_ACTION_TIMEOUT", hung["error"]["message"])
        # The lease was voided, so the hung driver is never handed out again.
        self.assertEqual(reused["error"]["code"], "INVALID_UI_SESSION")


class ClosingAnEndedSessionTests(unittest.IsolatedAsyncioTestCase):
    async def test_closing_a_session_appium_already_ended_still_succeeds(self) -> None:
        controller = AndroidMcpController(CONFIG)
        with patch(
            "logica.sesiones.flujo.create_device_driver",
            return_value=_AlreadyEndedByAppium(),
        ), patch(
            "logica.sesiones.flujo.close_driver",
            side_effect=RuntimeError("A session is either terminated or not started"),
        ):
            opened = await controller.open_ui_session()
            closed = await controller.close_ui_session(opened["data"]["session_id"])
            reopened = await controller.open_ui_session()

        self.assertTrue(closed["ok"], closed["error"])
        self.assertEqual(closed["data"], {"closed": True})
        # The slot really is free: a new flow can be opened straight away.
        self.assertTrue(reopened["ok"], reopened["error"])


class AppiumOutlivesTheLeaseTests(unittest.TestCase):
    def test_appium_idle_budget_exceeds_any_configured_lease(self) -> None:
        for idle in (30, 60, 300, 1800):
            config = SettingsDemoConfig(
                "http://127.0.0.1:4723", "emulator-5554", flow_idle_timeout_seconds=idle
            )
            self.assertGreater(appium_idle_seconds(config), idle)


class TimeoutEnvironmentTests(unittest.TestCase):
    def test_an_unset_or_blank_variable_keeps_the_default(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            self.assertEqual(seconds_from_env("ANDROID_MCP_ACTION_TIMEOUT", 90), 90)
        with patch.dict("os.environ", {"ANDROID_MCP_ACTION_TIMEOUT": "  "}):
            self.assertEqual(seconds_from_env("ANDROID_MCP_ACTION_TIMEOUT", 90), 90)

    def test_a_valid_value_is_used(self) -> None:
        with patch.dict("os.environ", {"ANDROID_MCP_ACTION_TIMEOUT": "45"}):
            self.assertEqual(seconds_from_env("ANDROID_MCP_ACTION_TIMEOUT", 90), 45)

    def test_unusable_values_are_refused_by_name(self) -> None:
        for raw in ("abc", "0", "-5", "1.5", "999999"):
            with self.subTest(raw=raw), patch.dict(
                "os.environ", {"ANDROID_MCP_ACTION_TIMEOUT": raw}
            ):
                with self.assertRaises(SystemExit) as refused:
                    seconds_from_env("ANDROID_MCP_ACTION_TIMEOUT", 90)
                self.assertIn("ANDROID_MCP_ACTION_TIMEOUT", str(refused.exception))


if __name__ == "__main__":
    unittest.main()
