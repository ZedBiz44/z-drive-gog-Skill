"""Offline tests for client isolation. No live accounts or Drive writes."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import drive_setup as setup


class ClientTest(unittest.TestCase):
    def test_scope(self):
        folder = "fixtureFolder"
        item = dict(id=folder, mimeType="application/vnd.google-apps.folder",
                    parents=["parent"], driveId="drive")
        with tempfile.TemporaryDirectory() as tmp, patch.object(
                setup, "gog", return_value={"file": item}) as mock:
            def run(code="TEST", root=folder, account="example"):
                return setup.prepare("agent", code, root, account, Path(tmp))
            reg = run()
            self.assertEqual(reg.stat().st_mode & 0o777, 0o600)
            self.assertEqual(reg, run())
            self.assertRaises(SystemExit, run, "../bad")
            self.assertRaises(SystemExit, run, root="differentFolder")
            self.assertRaises(SystemExit, run, account="other")
            self.assertEqual(mock.call_count, 2)
            for field, bad in [("parents", []), ("driveId", folder), ("trashed", True),
                               ("mimeType", "application/vnd.google-apps.shortcut")]:
                with patch.dict(item, {field: bad}):
                    self.assertRaises(SystemExit, run, "OTHER")
            reg.chmod(0o644)
            self.assertRaises(SystemExit, run)
            reg.unlink()
            reg.symlink_to(Path(tmp))
            self.assertRaises(SystemExit, run)


if __name__ == "__main__":
    unittest.main()
