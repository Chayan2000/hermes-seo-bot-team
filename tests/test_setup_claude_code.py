"""Tests for setup_claude_code.py (the Claude Code installer).

Run from the repo root:  python -m unittest discover -s tests -v
"""

import importlib.util
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "setup_claude_code.py")
spec = importlib.util.spec_from_file_location("setup_claude_code", SCRIPT)
scc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scc)


class ExtractPrompt(unittest.TestCase):
    def test_reads_block_and_stops_at_next_key(self):
        cfg = "agent:\n  system_prompt: |-\n    Line one.\n\n    - item\nplugins:\n  enabled: []\n"
        self.assertEqual(scc.extract_system_prompt(cfg), "Line one.\n\n- item\n")

    def test_missing_block_raises(self):
        with self.assertRaises(ValueError):
            scc.extract_system_prompt("agent:\n  name: x\n")

    def test_real_pilot_config(self):
        text = scc.extract_system_prompt(scc.PILOT_CONFIG.read_text(encoding="utf-8"))
        self.assertIn("You are seo-pilot", text)
        self.assertIn("## Gate commands", text)
        self.assertNotIn("fallback_providers", text)


class ProjectsHome(unittest.TestCase):
    CONFIG = scc.PILOT_CONFIG.read_text(encoding="utf-8")

    def build(self, vault):
        with mock.patch.dict(os.environ, {"OBSIDIAN_VAULT_PATH": vault}):
            return scc.build_pilot_skill(self.CONFIG, "python", "skills")

    def test_filled_from_environment(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertIn(f"Projects home: {Path(folder).resolve().as_posix()}.", self.build(folder))

    def test_not_set_means_ask(self):
        text = self.build("")
        self.assertIn("Projects home: not set.", text)
        self.assertNotRegex(text, r"__[A-Z_]+__")

    def test_every_bot_has_the_rule_and_no_personal_path(self):
        configs = sorted(scc.PILOT_CONFIG.parent.parent.glob("*/config.yaml"))
        self.assertEqual(len(configs), 7)
        for path in configs:
            text = path.read_text(encoding="utf-8")
            self.assertEqual(text.count("__PROJECTS_HOME__"), 1, path)
            self.assertNotRegex(text, r"MyBrain|[A-Z]:[\\/]", path)


class OauthPath(unittest.TestCase):
    def test_makes_absolute_and_warns_when_missing(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(scc.oauth_path(""), "")
            self.assertEqual(scc.oauth_path("no-such-file.json"), str(Path("no-such-file.json").resolve()))
        self.assertIn("not found", out.getvalue())
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(scc.oauth_path(__file__), str(Path(__file__).resolve()))
        self.assertEqual(out.getvalue(), "")


class Install(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.skills = Path(self.tmp.name).resolve() / ".claude" / "skills"

    def tearDown(self):
        self.tmp.cleanup()

    def run_installer(self):
        with redirect_stdout(io.StringIO()):
            return scc.main(["--skills-dir", str(self.skills), "--python", "C:/Py/python.exe", "--no-mcp"])

    def test_installs_every_repo_skill_and_the_command(self):
        self.assertEqual(self.run_installer(), 0)
        for src in scc.SKILLS_SRC.iterdir():
            if (src / "SKILL.md").is_file():
                self.assertTrue((self.skills / src.name / "SKILL.md").is_file(), src.name)
        self.assertEqual(list(self.skills.rglob("__pycache__")), [])

        pilot = (self.skills / "seo-pilot" / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(pilot.startswith("---\nname: seo-pilot\n"))
        self.assertIn("disable-model-invocation: true", pilot)
        self.assertNotRegex(pilot, r"__[A-Z_]+__")
        gate = (self.skills / "seo-quality-gates" / "scripts" / "check_report.py").as_posix()
        self.assertIn(f'"C:/Py/python.exe" "{gate}" report', pilot)
        self.assertTrue(pilot.rstrip().endswith("$ARGUMENTS"))

    def test_rerun_moves_old_copies_out_of_skills(self):
        self.run_installer()
        (self.skills / "seo-pilot" / "SKILL.md").write_text("edited", encoding="utf-8")
        self.run_installer()
        backups = list((self.skills.parent / "skills-backup").glob("*/seo-pilot/SKILL.md"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(encoding="utf-8"), "edited")
        self.assertNotEqual((self.skills / "seo-pilot" / "SKILL.md").read_text(encoding="utf-8"), "edited")


if __name__ == "__main__":
    unittest.main()
