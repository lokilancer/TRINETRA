import tempfile
import unittest
from pathlib import Path
from unittest import mock

import config
from modules import security, activity_log, audio, display, monitoring


class TestSecurity(unittest.TestCase):
    def test_resolve_under_root_blocks_traversal(self):
        with tempfile.TemporaryDirectory() as td:
            with mock.patch.object(config, "PC_ROOT", Path(td).resolve()):
                with self.assertRaises(ValueError):
                    security.resolve_under_root("../../etc/passwd")

    def test_protected_paths(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            with mock.patch.object(config, "PC_ROOT", root):
                self.assertTrue(security.is_protected(root / ".env"))
                self.assertTrue(security.is_protected(root / "modules" / "x.py"))
                self.assertFalse(security.is_protected(root / "notes.txt"))

    def test_activity_log_path_jail(self):
        with tempfile.TemporaryDirectory() as td:
            with mock.patch.object(config, "PC_ROOT", td), \
                 mock.patch.object(config, "ACTIVITY_LOG_PATH", Path("../escape.log")), \
                 mock.patch.object(config, "ENABLE_ACTIVITY_LOG", True):
                with self.assertRaises(ValueError):
                    activity_log._safe_log_path()

    def test_volume_rejects_unknown_action(self):
        with mock.patch("platform.system", return_value="Windows"):
            self.assertIn("Unsupported", audio.handle_volume("rm -rf"))

    def test_brightness_range(self):
        self.assertIn("Usage", display.handle_brightness(None))
        self.assertIn("Usage", display.handle_brightness(101))
        self.assertIn("Usage", display.handle_brightness(-1))

    def test_processes_read_only_signature(self):
        import inspect
        sig = inspect.signature(monitoring.get_top_processes)
        self.assertEqual(list(sig.parameters), ["limit"])


class TestFeatureGating(unittest.TestCase):
    def test_all_new_flags_default_false(self):
        for name in (
            "ENABLE_PROCESS_MONITOR", "ENABLE_DRIVE_INFO", "ENABLE_WIFI_INFO",
            "ENABLE_VOLUME_CONTROL", "ENABLE_BRIGHTNESS_CONTROL",
            "ENABLE_ACTIVITY_LOG", "ENABLE_AUTO_START",
        ):
            self.assertFalse(getattr(config, name, False), f"{name} must default off")


if __name__ == "__main__":
    unittest.main()
