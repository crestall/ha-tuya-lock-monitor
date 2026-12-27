"""Regression tests for unlock event timers."""

from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from homeassistant.core import is_callback

from custom_components.tuya_lock_monitor import coordinator


class UnlockResetTest(TestCase):
    def test_reset_runs_on_event_loop_and_keeps_key(self):
        """HA must recognize the scheduled function itself as a callback."""
        lock = SimpleNamespace(
            hass=Mock(), _unlock_reset_unsubs={}, _async_clear_unlock=Mock()
        )
        keys = ("unlock_fingerprint", "unlock_password", "unlock_card")
        with patch.object(coordinator, "async_call_later") as schedule:
            for key in keys:
                coordinator.TuyaLockCoordinator._schedule_unlock_reset(lock, key)

        self.assertEqual(schedule.call_count, len(keys))
        for key, call in zip(keys, schedule.call_args_list, strict=True):
            hass, delay, reset = call.args
            self.assertIs(hass, lock.hass)
            self.assertEqual(delay, 1)
            self.assertTrue(is_callback(reset))
            reset(None)
            lock._async_clear_unlock.assert_called_once_with(key)
            lock._async_clear_unlock.reset_mock()
