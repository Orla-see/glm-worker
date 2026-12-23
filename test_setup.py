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

    def run_codex(self, answers):
        with patch.object(Path, "home", return_value=self.root), \
                patch.dict(os.environ, {"CODEX_HOME": str(self.root/".codex")}), \
                patch.object(sys, "argv", ["setup.py", "codex"]), \
                patch("builtins.input", side_effect=AssertionError("terminal input")), \
                patch.object(setup.host, "find_cli", return_value=self.cli), \
                patch.object(setup.host, "check_cli"), \
                patch.object(setup.host, "enroll") as enroll, \
                patch.object(setup.discovery, "discover", return_value=(True,"ok")), \
                patch.object(setup, "probe") as probe, \
                patch("tkinter.Tk"), \
                patch("tkinter.messagebox.askyesno", side_effect=answers):
            setup.main()
            return enroll, probe

    def test_codex_without_terminal(self):
        dest = self.root/".codex/skills/glm-worker"
        rules = self.root/".codex/AGENTS.md"
        enroll, probe = self.run_codex([True, True, False])
        enroll.assert_called_once()
        probe.assert_not_called()
        self.assertTrue(setup.check(dest))
        self.assertEqual(rules.read_bytes(), setup.BLOCK)
        _, probe = self.run_codex([True, True, True])
        probe.assert_called_once_with(dest)
        self.assertEqual(rules.read_bytes(), setup.BLOCK)

    def test_codex_decline(self):
        with self.assertRaisesRegex(SystemExit, "已取消"):
            self.run_codex([False])
        self.assertFalse((self.root/".agents").exists())

    def test_codex_no_desktop(self):
        with patch("tkinter.Tk", side_effect=RuntimeError), self.assertRaises(SystemExit):
            setup.desktop_question("test")


    def test_exact_enabled_path(self):
        entry = {"name":"glm-worker", "enabled":True, "path":str(self.dest/"SKILL.md")}
        def result():
            return setup.discovery.evaluate([{"skills":[entry]}], self.dest)[0]
        self.assertIs(result(), True)
        entry["enabled"] = False
        self.assertIs(result(), False)
        entry.update(enabled=True, path=str(self.root/"other/SKILL.md"))
        self.assertIs(result(), False)

    def test_no_cli(self):
        with patch.object(setup.discovery, "executable", return_value=None):
            self.assertIsNone(setup.discovery.discover(self.dest)[0])

    def test_timeout(self):
        with patch.object(setup.discovery, "executable", return_value=self.cli), \
                patch.object(setup.discovery, "query", side_effect=setup.subprocess.TimeoutExpired("codex",20)):
            self.assertIsNone(setup.discovery.discover(self.dest)[0])

    def test_failed_discovery(self):
        self.install()
        with patch.object(setup.discovery, "discover", return_value=(False,"missing")), \
                patch.object(setup, "probe") as probe, self.assertRaises(SystemExit):
            setup.verify(self.dest, lambda *args:False, False)
        probe.assert_not_called()
        self.assertTrue(setup.check(self.dest))

    def test_migration(self):
        legacy = self.root/".agents/skills/glm-worker"
        rules = self.root/".codex/AGENTS.md"
        setup.update(legacy, rules, self.cli, True)
        self.run_codex([True, True, False])
        self.assertFalse(legacy.exists())
        self.assertTrue(setup.check(self.root/".codex/skills/glm-worker"))
        self.assertEqual(rules.read_bytes(), setup.BLOCK)

    def test_keep_custom_legacy(self):
        legacy = self.root/".agents/skills/glm-worker"
        setup.update(legacy, self.rules, self.cli, False)
        (legacy/"notes.md").write_text("keep")
        with self.assertRaises(SystemExit):
            self.run_codex([True, False])
        self.assertTrue((legacy/"notes.md").exists())

    def test_failed_model(self):
        self.install()
        with patch.object(setup.discovery, "discover", return_value=(True,"ok")), \
                patch.object(setup,"probe",side_effect=setup.subprocess.CalledProcessError(1, "probe")), \
                self.assertRaises(SystemExit):
            setup.verify(self.dest, lambda *args:True, True)
        self.assertTrue(setup.check(self.dest))


if __name__ == "__main__":
    unittest.main()
