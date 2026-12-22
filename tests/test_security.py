import tempfile
import unittest
from pathlib import Path

from modules.security import PathSecurityError, validate_path, is_sensitive_path


class PathSecurityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.sub = self.root / "folder"
        self.sub.mkdir()
        (self.sub / "hello.txt").write_text("hello", encoding="utf-8")
        self.outside = Path(self.temp.name).parent / (Path(self.temp.name).name + "_outside")
        self.outside.mkdir(exist_ok=True)
        (self.outside / "secret.txt").write_text("secret", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()
        try:
            for item in self.outside.iterdir():
                item.unlink()
            self.outside.rmdir()
        except OSError:
            pass

    def test_valid_relative_path(self):
        result = validate_path(self.root, self.root, "folder/hello.txt")
        self.assertEqual(result, self.sub / "hello.txt")

    def test_parent_traversal_rejected(self):
        with self.assertRaises(PathSecurityError):
            validate_path(self.root, self.sub, "../../outside/secret.txt")

    def test_absolute_outside_path_rejected(self):
        with self.assertRaises(PathSecurityError):
            validate_path(self.root, self.root, str(self.outside / "secret.txt"))

    def test_sensitive_path_detected(self):
        self.assertTrue(is_sensitive_path(self.root, self.root / ".env"))
        self.assertTrue(is_sensitive_path(self.root, self.root / ".git" / "config"))
        self.assertFalse(is_sensitive_path(self.root, self.sub / "hello.txt"))

    def test_symlink_escape_rejected_when_supported(self):
        link = self.root / "escape"
        try:
            link.symlink_to(self.outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation is not permitted on this Windows setup.")
        with self.assertRaises(PathSecurityError):
            validate_path(self.root, self.root, "escape/secret.txt")

    def test_in_root_symlink_rejected_when_supported(self):
        link = self.root / "inside-link"
        try:
            link.symlink_to(self.sub, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation is not permitted on this Windows setup.")
        with self.assertRaises(PathSecurityError):
            validate_path(self.root, self.root, "inside-link/hello.txt")


if __name__ == "__main__":
    unittest.main()
