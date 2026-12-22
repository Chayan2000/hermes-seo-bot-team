"""Tests for setup_antigravity.py (the Antigravity plugin installer).

Run from the repo root:  python -m unittest discover -s tests -v
"""

import importlib.util
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "setup_antigravity.py")
spec = importlib.util.spec_from_file_location("setup_antigravity", SCRIPT)
sa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sa)


class Install(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.plugins = Path(self.tmp.name).resolve() / "config" / "plugins"
        self.plugin = self.plugins / "seo-pilot"
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("GOOGLE_OAUTH_CLIENT_FILE", None)

    def tearDown(self):
        self.tmp.cleanup()

    def run_installer(self, *extra, has_module=True):
        done = mock.Mock(returncode=0 if has_module else 1)
        with redirect_stdout(io.StringIO()), mock.patch.object(sa.subprocess, "run", return_value=done):
            self.assertEqual(sa.main(["--plugins-dir", str(self.plugins), "--python", "C:/Py/python.exe", *extra]), 0)

    def server(self):
        cfg = json.loads((self.plugin / "mcp_config.json").read_text(encoding="utf-8"))
        return cfg["mcpServers"]["google_search_analytics"]

    def test_builds_plugin(self):
        self.run_installer("--oauth-client", "C:/keys/client.json")
        self.assertEqual(json.loads((self.plugin / "plugin.json").read_text(encoding="utf-8"))["name"], "seo-pilot")
        for name in sa.shared.repo_skills():
            self.assertTrue((self.plugin / "skills" / name / "SKILL.md").is_file(), name)
        self.assertEqual(list(self.plugin.rglob("__pycache__")), [])
        self.assertEqual(self.server(), {
            "command": "C:/Py/python.exe",
            "args": ["-m", "google_search_analytics_mcp.server"],
            "env": {"GOOGLE_OAUTH_CLIENT_FILE": "C:/keys/client.json"},
        })

    def test_command_text(self):
        self.run_installer("--no-mcp")
        text = (self.plugin / "skills" / "seo-pilot" / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: seo-pilot\n"))
        self.assertIn("disable-model-invocation: true", text)
        self.assertNotRegex(text, r"__[A-Z_]+__")
        self.assertNotIn("$ARGUMENTS", text)
        self.assertNotIn("Claude Code", text)
        gate = (self.plugin / "skills" / "seo-quality-gates" / "scripts" / "check_report.py").as_posix()
        self.assertIn(f'"C:/Py/python.exe" "{gate}" report', text)

    def test_mcp_left_out_when_unavailable(self):
        self.run_installer(has_module=False)
        self.assertFalse((self.plugin / "mcp_config.json").exists())

    def test_rerun_backs_up_and_keeps_oauth_path(self):
        self.run_installer("--oauth-client", "C:/keys/client.json")
        (self.plugin / "plugin.json").write_text("edited", encoding="utf-8")
        (self.plugin / "skills" / "stale").mkdir()
        self.run_installer()
        self.assertEqual(self.server()["env"]["GOOGLE_OAUTH_CLIENT_FILE"], "C:/keys/client.json")
        self.assertFalse((self.plugin / "skills" / "stale").exists())
        saved = list((self.plugins.parent / "plugins-backup").glob("*/seo-pilot/plugin.json"))
        self.assertEqual([p.read_text(encoding="utf-8") for p in saved], ["edited"])


if __name__ == "__main__":
    unittest.main()
