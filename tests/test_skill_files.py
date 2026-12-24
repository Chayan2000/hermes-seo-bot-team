"""Tests for the skill files: links between them, and the small helper scripts.

Run from the repo root:  python -m unittest discover -s tests -v
"""

import csv
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "skills" / "seo"
PILOT = SKILLS / "seo-pilot-workflow"
MENTION = re.compile(r"\b((?:references|scripts|templates)/[\w.-]+\.(?:md|py|sh))")


def run(script, *args, **env):
    return subprocess.run([sys.executable, "-B", str(script), *map(str, args)], capture_output=True,
                          text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8", **env})


class Links(unittest.TestCase):
    def test_every_mentioned_file_exists(self):
        """A mention resolves in its own skill, or in a skill named earlier on the same line."""
        names = [p.name for p in SKILLS.iterdir() if p.is_dir()]
        missing = []
        for md in SKILLS.rglob("*.md"):
            own = md.relative_to(SKILLS).parts[0]
            for n, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
                for m in MENTION.finditer(line):
                    named = [s for s in names if s in line[:m.start()]]
                    if not any((SKILLS / s / m.group(1)).is_file() for s in [own, *named]):
                        missing.append(f"{md.relative_to(SKILLS)}:{n} {m.group(1)}")
        self.assertEqual(missing, [])

    def test_stages_named_by_the_pilot_exist_in_their_skill(self):
        table = (PILOT / "SKILL.md").read_text(encoding="utf-8")
        row = next(l for l in table.splitlines() if l.startswith("| seo-writer |"))
        writing = (SKILLS / "seo-writing-stage" / "SKILL.md").read_text(encoding="utf-8")
        for stage in re.findall(r"`([\w-]+)`", row)[1:]:
            self.assertRegex(writing, rf"(?m)^## {stage}\b")


class Scripts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def test_all_compile(self):
        for py in SKILLS.rglob("*.py"):
            compile(py.read_text(encoding="utf-8"), str(py), "exec")

    def test_slate_html_edits(self):
        spec = importlib.util.spec_from_file_location("slate_html", PILOT / "scripts" / "slate_html.py")
        sh = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sh)
        editor = ('<div data-slate-node="element"><span data-slate-string="true">Blue </span><strong>'
                  '<span data-slate-string="true">widgets</span></strong><a href="/a">'
                  '<span data-slate-string="true">here</span></a></div>')
        clean = sh.ser(editor)
        self.assertEqual(clean, '<p>Blue <strong>widgets</strong><a href="/a">here</a></p>')
        self.assertIn("Red ", sh.apply_edits(clean, [("Blue ", "Red ")]))
        with self.assertRaises(ValueError):
            sh.apply_edits(clean, [("not there", "x")])

    def test_parse_ga4_daily(self):
        raw = self.tmp / "raw.json"
        out = self.tmp / "out.csv"
        text = "Empty Summary Totals\n\tTotal\t\n£1,200\n\t1\tOrganic Search\t900\t1\n\t2\tDirect\t300\t1\n"
        raw.write_text(json.dumps({"20260105|lifecycle-traffic-acquisition-v2": {"ok": True, "text": text}}), encoding="utf-8")
        r = run(PILOT / "scripts" / "parse_ga4_daily.py", raw, out)
        self.assertEqual(r.returncode, 0, r.stderr)
        row = next(csv.DictReader(out.read_text(encoding="utf-8").splitlines()))
        self.assertEqual((row["date"], row["sessions"], row["sessions_organic_search"], row["complete"]),
                         ("2026-01-05", "1200.0", "900.0", "False"))

    @unittest.skipUnless(importlib.util.find_spec("websockets"), "needs websockets")
    def test_cdp_daemon_says_what_is_missing(self):
        r = run(PILOT / "scripts" / "cdp_daemon.py", self.tmp / "work", CHROME_USER_DATA_DIR=str(self.tmp))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("remote debugging", r.stderr)

    @unittest.skipUnless(importlib.util.find_spec("docx"), "needs python-docx")
    def test_build_posts(self):
        front = ('---\ntitle: "Blue Widgets"\nmeta_description: "About blue widgets"\nsummary_line: "s"\n'
                 'slug: "/blog/{0}"\nprimary_keyword: "blue widgets"\nauthor: "A"\nhero_image_alt: "x"\n---\n')
        body = "# Blue Widgets\n\nSee [our page](https://example.com/w).\n\n1. One\n2. Two\n\n| A | B |\n|---|---|\n| 1 | 2 |\n"
        faq = "\n## Frequently Asked Questions (FAQs)\n\n**1. What is it?**\nA widget.\n"
        src = self.tmp / "posts"
        src.mkdir()
        (src / "with-faq.md").write_text(front.format("with-faq") + body + faq, encoding="utf-8")
        (src / "no-faq.md").write_text(front.format("no-faq") + body, encoding="utf-8")
        out = self.tmp / "out"
        r = run(SKILLS / "seo-writing-stage" / "scripts" / "build_posts.py", src, out,
                "https://example.com", "Example", "--lang", "en-GB")
        self.assertEqual(r.returncode, 0, r.stderr)

        def schema(name):
            return [json.loads(x) for x in re.findall(r"<script[^>]*>(.*?)</script>", (out / name).read_text(encoding="utf-8"), re.S)]
        self.assertEqual([s["@type"] for s in schema("with-faq-schema.html")], ["Article", "FAQPage"])
        self.assertEqual([s["@type"] for s in schema("no-faq-schema.html")], ["Article"])
        self.assertEqual(schema("no-faq-schema.html")[0]["inLanguage"], "en-GB")
        self.assertIn('<a href="https://example.com/w">our page</a>', (out / "with-faq-body.html").read_text(encoding="utf-8"))
        self.assertTrue((out / "with-faq.docx").is_file())


if __name__ == "__main__":
    unittest.main()
