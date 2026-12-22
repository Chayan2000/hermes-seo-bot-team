"""Tests for setup_codex.py (the Codex installer).

Run from the repo root:  python -m unittest discover -s tests -v
"""

import importlib.util
import io
import os
import tempfile
import tomllib
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "setup_codex.py")
spec = importlib.util.spec_from_file_location("setup_codex", SCRIPT)
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)

PY = "C:/Py/python.exe"
OAUTH = "C:/keys/client.json"


class Skills(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.skills = Path(self.tmp.name).resolve() / ".agents" / "skills"

    def run_installer(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(sc.main(["--skills-dir", str(self.skills), "--python", PY, "--no-mcp"]), 0)

    def test_installs_skills_and_explicit_only_command(self):
        self.run_installer()
        for name in sc.shared.repo_skills():
            self.assertTrue((self.skills / name / "SKILL.md").is_file(), name)
        text = (self.skills / "seo-pilot" / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: seo-pilot\n"))
        self.assertNotRegex(text, r"__[A-Z_]+__")
        self.assertNotIn("$ARGUMENTS", text)
        self.assertNotIn("Claude Code", text)
        gate = (self.skills / "seo-quality-gates" / "scripts" / "check_report.py").as_posix()
        self.assertIn(f'"{PY}" "{gate}" report', text)
        self.assertIn(f"{(self.skills / 'seo-pilot-workflow' / 'SKILL.md').as_posix()}`, and read it", text)
        policy = (self.skills / "seo-pilot" / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("allow_implicit_invocation: false", policy)

    def test_rerun_moves_old_copies_out(self):
        self.run_installer()
        self.run_installer()
        saved = list((self.skills.parent / "skills-backup").glob("*/seo-pilot/SKILL.md"))
        self.assertEqual(len(saved), 1)


class RegisterMcp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.config = Path(self.tmp.name) / "config.toml"
        self.config.write_text("old = true\n", encoding="utf-8")

    def register(self, codes, codex="codex"):
        """codes: exit codes of the import check, `mcp get` and `mcp add`, in order."""
        results = [mock.Mock(returncode=c, stdout="", stderr="") for c in codes]
        out = io.StringIO()
        with redirect_stdout(out), mock.patch.object(sc.subprocess, "run", side_effect=results) as run:
            sc.register_mcp(codex, PY, OAUTH, self.config, "STAMP")
        return [c.args[0] for c in run.call_args_list], out.getvalue()

    def test_adds_server_and_backs_up_config(self):
        calls, _ = self.register([0, 1, 0])
        self.assertEqual(calls[-1], ["codex", "mcp", "add", "google_search_analytics", "--env",
                                     f"GOOGLE_OAUTH_CLIENT_FILE={OAUTH}", "--", PY, "-m",
                                     "google_search_analytics_mcp.server"])
        self.assertEqual(self.config.with_name("config.toml.bak-STAMP").read_text(encoding="utf-8"), "old = true\n")

    def test_leaves_existing_server_alone(self):
        calls, out = self.register([0, 0])
        self.assertEqual(len(calls), 2)
        self.assertIn("already registered", out)

    def test_prints_valid_toml_without_codex(self):
        _, out = self.register([0], codex="")
        server = tomllib.loads(out[out.index("[mcp_servers"):])["mcp_servers"]["google_search_analytics"]
        self.assertEqual(server["command"], PY)
        self.assertEqual(server["env"]["GOOGLE_OAUTH_CLIENT_FILE"], OAUTH)


if __name__ == "__main__":
    unittest.main()
