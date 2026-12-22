"""Tests for setup_gemini_cli.py (the Gemini CLI extension installer).

Run from the repo root:  python -m unittest discover -s tests -v
"""

import importlib.util
import io
import json
import os
import shutil
import tempfile
import tomllib
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "setup_gemini_cli.py")
spec = importlib.util.spec_from_file_location("setup_gemini_cli", SCRIPT)
sg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sg)

PY = "C:/Py/python.exe"
OAUTH = "C:/keys/client.json"


class Install(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        home = Path(self.tmp.name).resolve()
        self.root = home / ".gemini"
        self.ext = self.root / "seo-pilot-extension"
        self.installed = self.root / "extensions" / "seo-pilot"
        env = mock.patch.dict(os.environ, {"GEMINI_CLI_HOME": str(home)})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("GOOGLE_OAUTH_CLIENT_FILE", None)
        self.calls = []

    def fake_run(self, cmd, **_):
        """Stand in for Python's import check and for `gemini extensions ...`."""
        if cmd[1] == "extensions":
            self.calls.append(cmd[2:])
            if cmd[2] == "install" and self.install_works:
                shutil.copytree(cmd[3], self.installed)
            elif cmd[2] == "uninstall":
                shutil.rmtree(self.installed)
            return mock.Mock(returncode=0, stdout="", stderr="")
        return mock.Mock(returncode=0 if self.has_module else 1)

    def run_installer(self, *extra, has_module=True, install_works=True, gemini="gemini", code=0):
        self.has_module, self.install_works = has_module, install_works
        with redirect_stdout(io.StringIO()) as out, mock.patch.object(sg.subprocess, "run", self.fake_run):
            self.assertEqual(sg.main(["--gemini", gemini, "--python", PY, *extra]), code)
        return out.getvalue()

    def manifest(self):
        return json.loads((self.ext / "gemini-extension.json").read_text(encoding="utf-8"))

    def test_builds_and_installs_extension(self):
        self.run_installer("--oauth-client", OAUTH)
        for name in sg.shared.repo_skills():
            self.assertTrue((self.installed / "skills" / name / "SKILL.md").is_file(), name)
        self.assertEqual(self.manifest()["name"], "seo-pilot")
        self.assertEqual(self.manifest()["mcpServers"], {"google-search-analytics": {
            "command": PY, "args": ["-m", "google_search_analytics_mcp.server"],
            "env": {"GOOGLE_OAUTH_CLIENT_FILE": OAUTH}}})
        self.assertEqual(self.calls, [["install", str(self.ext)]])

    def test_reports_when_not_installed(self):
        self.assertIn("NOT installed", self.run_installer(gemini="", code=1))
        self.assertIn("FAILED", self.run_installer(install_works=False, code=1))

    def test_command_is_valid_toml(self):
        self.run_installer("--no-mcp")
        cmd = tomllib.loads((self.ext / "commands" / "seo-pilot.toml").read_text(encoding="utf-8"))
        prompt = cmd["prompt"]
        self.assertTrue(prompt.rstrip().endswith("{{args}}"))
        self.assertNotRegex(prompt, r"__[A-Z_]+__")
        self.assertNotIn("Claude Code", prompt)
        gate = (self.installed / "skills" / "seo-quality-gates" / "scripts" / "check_report.py").as_posix()
        self.assertIn(f'"{PY}" "{gate}" report', prompt)
        self.assertNotIn("mcpServers", self.manifest())

    def test_refuses_text_gemini_would_run(self):
        with mock.patch.object(sg.shared, "build_pilot_skill", return_value="run !{dir}"):
            with self.assertRaises(ValueError):
                sg.build_command(PY, self.ext / "skills")

    def test_mcp_left_out_when_unavailable(self):
        self.run_installer(has_module=False)
        self.assertNotIn("mcpServers", self.manifest())

    def test_rerun_backs_up_and_keeps_oauth_path(self):
        self.run_installer("--oauth-client", OAUTH)
        (self.installed / "stale.txt").write_text("x", encoding="utf-8")
        self.run_installer()
        self.assertFalse((self.installed / "stale.txt").exists())
        self.assertEqual(len(list((self.root / "extensions-backup").glob("*/seo-pilot/stale.txt"))), 1)
        self.assertEqual([c[0] for c in self.calls], ["install", "uninstall", "install"])
        self.assertEqual(self.manifest()["mcpServers"]["google-search-analytics"]["env"],
                         {"GOOGLE_OAUTH_CLIENT_FILE": OAUTH})


if __name__ == "__main__":
    unittest.main()
