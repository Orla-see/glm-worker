"""Offline tests. No Windows credentials or external services used."""
import os
import sys
import unittest
import uuid
import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import setup
import worker


class InstallTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.gettempdir()).resolve()/("试用 glm " + uuid.uuid4().hex)
        self.root.mkdir()
        self.addCleanup(shutil.rmtree, self.root)
        self.dest = self.root/"skills/glm-worker"
        self.rules = self.root/"AGENTS.md"
        self.cli = self.root/"fake tools/claude.exe"

    def install(self, auto=True):
        setup.update(self.dest, self.rules, self.cli, auto)

    def test_clean(self):
        self.install(False)
        self.assertFalse(self.rules.exists())
        self.assertTrue(setup.check(self.dest))
        setup.uninstall(self.dest, self.rules)
        self.assertFalse(self.dest.exists())

    def test_repeat_and_restore(self):
        old = b"\xef\xbb\xbf# Original\r\nNo final newline"
        self.rules.write_bytes(old)
        self.install()
        self.install()
        self.assertEqual(self.rules.read_bytes(), old + setup.BLOCK)
        self.install(False)
        self.assertEqual(self.rules.read_bytes(), old)
        self.install()
        (self.dest/"notes.txt").write_text("keep")
        setup.uninstall(self.dest, self.rules)
        self.assertEqual(self.rules.read_bytes(), old)
        self.assertTrue((self.dest/"notes.txt").exists())

    def test_modified(self):
        self.install()
        (self.dest/"SKILL.md").write_text("local edit")
        with self.assertRaises(SystemExit):
            self.install()
        with self.assertRaises(SystemExit):
            setup.uninstall(self.dest, self.rules)

    def test_existing(self):
        self.dest.mkdir(parents=True)
        with self.assertRaises(SystemExit):
            self.install()

    def test_launch(self):
        with patch("subprocess.run") as run:
            run.return_value.returncode = 0
            run.return_value.stdout = b'{"result":"test-marker","modelUsage":{"glm-5.3-flash":{}}}'
            value = worker.request("sum", "test-marker", self.cli)
            self.assertEqual(value, "[redacted]")
            args, kwargs = run.call_args
            self.assertNotIn("test-marker", str(args))
            self.assertNotIn(b"test-marker", kwargs["input"])
            self.assertFalse(Path(kwargs["cwd"]).exists())
            self.assertEqual(kwargs["env"]["ANTHROPIC_BASE_URL"], "https://open.bigmodel.cn/api/anthropic")

    def test_cancel(self):
        with patch.object(setup.host, "read_key", return_value=None), \
                patch("tkinter.Tk"), patch("tkinter.simpledialog.askstring", return_value=None) as ask:
            with self.assertRaises(SystemExit):
                setup.host.enroll()
            self.assertEqual(ask.call_args.kwargs["show"], "*")


if __name__ == "__main__":
    unittest.main()
