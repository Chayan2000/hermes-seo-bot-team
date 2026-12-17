"""Tests for skills/seo/seo-quality-gates/scripts/check_report.py.

Run from the repo root:  python -m unittest discover -s tests -v
"""

import csv
import importlib.util
import json
import os
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "skills", "seo", "seo-quality-gates", "scripts", "check_report.py")
spec = importlib.util.spec_from_file_location("check_report", SCRIPT)
cr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cr)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.data_file = os.path.join(self.dir, "gsc pages export.csv")
        with open(self.data_file, "w", encoding="utf-8") as fh:
            fh.write("page,clicks\n/,10\n")

    def tearDown(self):
        self.tmp.cleanup()

    def good_report(self, **over):
        rep = {
            "stage": "keyword-research",
            "specialist": "seo-pilot",
            "status": "complete",
            "findings": [{
                "title": "Service page targets no commercial keyword",
                "severity": "High",
                "evidence": f"{self.data_file} (row 2); GSC API 2026-12-01 to 2026-12-14, page=/services/",
                "recommendation": "Map 'emergency plumber leeds' (320/mo) to /services/ and use it in the H1.",
                "effort": "Low",
            }],
            "artifacts": [self.data_file],
            "next_action_needed": "content-audit",
            "blockers": [],
            "summary": "Found 12 keyword gaps. The top 3 are commercial terms with no mapped page.",
        }
        rep.update(over)
        return rep

    def write(self, obj, name="report.json"):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(obj if isinstance(obj, str) else json.dumps(obj))
        return path

    def run_report(self, obj, **kw):
        return cr.check_report(self.write(obj), **kw)


class ReportTests(Base):
    def test_good_report_passes(self):
        res = self.run_report(self.good_report(), stage="keyword-research", specialist="seo-pilot",
                              next_stages={"content-audit", "none"})
        self.assertEqual(res.failures, [])

    def test_invalid_json(self):
        res = self.run_report("{not json")
        self.assertFalse(res.passed)
        self.assertIn("not valid JSON", res.failures[0])

    def test_missing_field(self):
        rep = self.good_report()
        del rep["blockers"]
        res = self.run_report(rep)
        self.assertTrue(any("missing field 'blockers'" in f for f in res.failures))

    def test_bad_enums(self):
        rep = self.good_report(status="done")
        rep["findings"][0]["severity"] = "Urgent"
        rep["findings"][0]["effort"] = "Tiny"
        res = self.run_report(rep)
        text = "\n".join(res.failures)
        self.assertIn("status", text)
        self.assertIn("severity 'Urgent'", text)
        self.assertIn("effort 'Tiny'", text)

    def test_wrong_stage_and_specialist(self):
        res = self.run_report(self.good_report(), stage="content-audit", specialist="seo-writer")
        self.assertEqual(len(res.failures), 2)

    def test_next_stage_not_allowed(self):
        res = self.run_report(self.good_report(next_action_needed="tech-audit"),
                              next_stages={"content-audit", "none"})
        self.assertTrue(any("next_action_needed" in f for f in res.failures))

    def test_next_stage_with_explanation_ok(self):
        rep = self.good_report(next_action_needed="content-audit - check the 3 mapped pages")
        res = self.run_report(rep, next_stages={"content-audit"})
        self.assertEqual(res.failures, [])

    def test_blocked_needs_blockers(self):
        res = self.run_report(self.good_report(status="blocked"))
        self.assertTrue(any("blocked" in f for f in res.failures))

    def test_complete_without_findings_warns(self):
        res = self.run_report(self.good_report(findings=[]))
        self.assertTrue(res.passed)
        self.assertEqual(len(res.warnings), 1)

    def test_evidence_missing_path(self):
        rep = self.good_report()
        rep["findings"][0]["evidence"] = os.path.join(self.dir, "nope.csv")
        res = self.run_report(rep)
        self.assertTrue(any("path does not exist" in f for f in res.failures))

    def test_evidence_path_check_can_be_skipped(self):
        rep = self.good_report(artifacts=[os.path.join(self.dir, "later.xlsx")])
        rep["findings"][0]["evidence"] = os.path.join(self.dir, "nope.csv")
        res = self.run_report(rep, check_paths=False)
        self.assertEqual(res.failures, [])

    def test_evidence_path_with_note_after_dash(self):
        rep = self.good_report()
        rep["findings"][0]["evidence"] = f"{self.data_file} — rows 2-9 show the drop"
        self.assertEqual(self.run_report(rep).failures, [])

    def test_evidence_url_ok(self):
        rep = self.good_report()
        rep["findings"][0]["evidence"] = "https://example.com/services/ (H1 is 'Welcome')"
        self.assertEqual(self.run_report(rep).failures, [])

    def test_evidence_api_without_date(self):
        rep = self.good_report()
        rep["findings"][0]["evidence"] = "GSC API, last 28 days"
        res = self.run_report(rep)
        self.assertTrue(any("no date" in f for f in res.failures))

    def test_evidence_vague(self):
        rep = self.good_report()
        rep["findings"][0]["evidence"] = "seen during review"
        res = self.run_report(rep)
        self.assertTrue(any("not an absolute path" in f for f in res.failures))

    def test_evidence_relative_path(self):
        rep = self.good_report()
        rep["findings"][0]["evidence"] = "output/data.csv"
        res = self.run_report(rep)
        self.assertTrue(any("relative path" in f for f in res.failures))

    def test_evidence_notes_with_trailing_file(self):
        rep = self.good_report()
        rep["findings"][0]["evidence"] = ("office removals london 5,920 impr pos 26.0; office movers london 2,903 pos 16.4; "
                                          f"page /removals-relocation/ 99,381 impr. File: {self.data_file}")
        self.assertEqual(self.run_report(rep).failures, [])

    def test_evidence_notes_with_missing_file(self):
        rep = self.good_report()
        rep["findings"][0]["evidence"] = f"row 4 shows the drop; File: {os.path.join(self.dir, 'gone.json')} (sheet 2)"
        res = self.run_report(rep)
        self.assertTrue(any("path does not exist" in f for f in res.failures))

    def test_evidence_site_paths_only(self):
        rep = self.good_report()
        rep["findings"][0]["evidence"] = "/guides/office-move-cost/ 4,473 impr pos 32.3"
        res = self.run_report(rep)
        self.assertTrue(any("not an absolute path" in f for f in res.failures))

    def test_by_market_is_not_a_date(self):
        rep = self.good_report(summary="I grouped keywords by market and intent. By March is a deadline.")
        res = self.run_report(rep)
        hits = [f for f in res.failures if "timeline" in f]
        self.assertEqual(len(hits), 1)
        self.assertIn("By March", hits[0])

    def test_evidence_as_list(self):
        rep = self.good_report()
        rep["findings"][0]["evidence"] = [self.data_file, "https://example.com/"]
        self.assertEqual(self.run_report(rep).failures, [])

    def test_artifact_relative_and_missing(self):
        rep = self.good_report(artifacts=["output/x.xlsx", os.path.join(self.dir, "missing.xlsx")])
        res = self.run_report(rep)
        text = "\n".join(res.failures)
        self.assertIn("absolute", text)
        self.assertIn("does not exist", text)

    def test_summary_too_long(self):
        rep = self.good_report(summary="One. Two. Three. Four.")
        res = self.run_report(rep)
        self.assertTrue(any("4 sentences" in f for f in res.failures))

    def test_summary_decimals_not_split(self):
        rep = self.good_report(summary="CTR fell from 3.2% to 1.1% on 4 pages. Clicks fell 41%.")
        self.assertEqual(self.run_report(rep).failures, [])

    def test_timeline_language(self):
        for phrase in ("Do this in Week 1.", "Fix within 30 days.", "Ship by end of Q2.",
                       "Start next week.", "Takes 2-4 weeks.", "Due by March."):
            rep = self.good_report()
            rep["findings"][0]["recommendation"] = "Rewrite the H1 to include the keyword. " + phrase
            res = self.run_report(rep)
            self.assertTrue(any("timeline" in f for f in res.failures), phrase)

    def test_implementation_claim(self):
        rep = self.good_report(summary="We have updated the titles on 12 pages.")
        res = self.run_report(rep)
        self.assertTrue(any("report-only" in f for f in res.failures))

    def test_vague_recommendation(self):
        rep = self.good_report()
        rep["findings"][0]["recommendation"] = "Improve this."
        res = self.run_report(rep)
        self.assertTrue(any("too vague" in f for f in res.failures))

    def test_placeholder(self):
        rep = self.good_report()
        rep["findings"][0]["recommendation"] = "Use the title '[Primary Keyword] | Brand' on the page."
        res = self.run_report(rep)
        self.assertTrue(any("placeholder" in f for f in res.failures))

    def test_cli_exit_codes(self):
        good = self.write(self.good_report(), "good.json")
        bad = self.write(self.good_report(status="nope"), "bad.json")
        self.assertEqual(cr.main(["report", good]), 0)
        self.assertEqual(cr.main(["report", bad]), 1)
        self.assertEqual(cr.main(["report", os.path.join(self.dir, "missing.json")]), 2)


class MetaTests(Base):
    HEAD = ["URL", "Primary Keyword", "Current Title", "Suggested Title", "Current Meta", "Suggested Meta"]

    def title(self, base):
        return (base + " | Leeds Plumbing Experts Since 1998 Ltd")[:55]

    def meta(self, kw):
        text = (f"{kw.capitalize()} from a Gas Safe team with fixed prices, 60 minute call-outs and "
                "a 12 month guarantee on all work. Call today for a free quote now.")
        return (text + " Book online in minutes.")[:155]

    def sheet(self, rows, name="meta.csv"):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(self.HEAD)
            w.writerows(rows)
        return path

    def row(self, url="/services/", kw="emergency plumber", title=None, meta=None):
        return [url, kw, "old", title or self.title("Emergency Plumber Leeds"), "old", meta or self.meta(kw)]

    def test_good_sheet_passes(self):
        res, n = cr.check_meta(self.sheet([self.row(), self.row("/", "plumber leeds",
                                                                 self.title("Plumber Leeds 24/7"))]))
        self.assertEqual(res.failures, [])
        self.assertEqual(n, 2)

    def test_lengths(self):
        res, _ = cr.check_meta(self.sheet([self.row(title="Emergency Plumber", meta="emergency plumber, short.")]))
        text = "\n".join(res.failures)
        self.assertIn("title is 17 chars", text)
        self.assertIn("meta is 25 chars", text)

    def test_dash_and_homepage(self):
        t = self.title("Emergency Plumber — Leeds")
        res, _ = cr.check_meta(self.sheet([self.row(url="/homepage/", title=t)]))
        text = "\n".join(res.failures)
        self.assertIn("dash", text)
        self.assertIn("homepage", text)

    def test_advice_text(self):
        t = "Add the keyword emergency plumber to the start of title"
        res, _ = cr.check_meta(self.sheet([self.row(title=t)]))
        self.assertTrue(any("advice" in f for f in res.failures))

    def test_duplicate_titles(self):
        res, _ = cr.check_meta(self.sheet([self.row("/a/"), self.row("/b/")]))
        self.assertTrue(any("duplicate" in f for f in res.failures))

    def test_keyword_position(self):
        t = self.title("Fixed Price Callouts in Leeds | Emergency Plumber")
        res, _ = cr.check_meta(self.sheet([self.row(title=t)]))
        self.assertTrue(any("start with the keyword" in f for f in res.failures))

    def test_xlsx(self):
        try:
            import openpyxl
        except ImportError:
            self.skipTest("openpyxl not installed")
        path = os.path.join(self.dir, "meta.xlsx")
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(["Title/Meta rewrite"])  # title row above the header
        ws.append(self.HEAD)
        ws.append(self.row())
        wb.save(path)
        res, n = cr.check_meta(path)
        self.assertEqual(res.failures, [])
        self.assertEqual(n, 1)

    def test_xlsx_finds_meta_sheet_after_action_sheet(self):
        try:
            import openpyxl
        except ImportError:
            self.skipTest("openpyxl not installed")
        path = os.path.join(self.dir, "pack.xlsx")
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Priority list"
        ws.append(["Priority", "Page", "What to change"])
        ws.append(["P1", "https://example.com/a/", "Rewrite the sell page: title, meta and H1 to lead with the keyword"])
        ws2 = wb.create_sheet("Titles and Metas")
        ws2.append(self.HEAD)
        ws2.append(self.row())
        wb.save(path)
        res, n = cr.check_meta(path)
        self.assertEqual(res.failures, [])
        self.assertEqual(n, 1)

    def test_one_cell_matching_every_header_is_not_a_header(self):
        path = os.path.join(self.dir, "keywords.csv")
        with open(path, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["keyword", "target_url", "action", "priority"])
            w.writerow(["office clearance", "https://example.com/a/",
                        "optimise page (title, meta, headings, internal links)", "High"])
        self.assertEqual(cr.main(["meta", path]), 2)

    def test_no_header_is_usage_error(self):
        path = os.path.join(self.dir, "x.csv")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("a,b\n1,2\n")
        self.assertEqual(cr.main(["meta", path]), 2)


if __name__ == "__main__":
    unittest.main()
