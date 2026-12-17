#!/usr/bin/env python3
"""Automatic quality gates for SEO team output.

Two checks:

  report   Validate a stage report JSON (seo-output-validator schema):
           structure, allowed values, evidence (absolute path that exists,
           URL, or dated API reference), artifacts, summary length, and
           report-only rules (no timelines, no "we changed the site").

  meta     Validate a title/meta rewrite sheet (.xlsx or .csv): lengths,
           no dashes, homepage written as "/", no placeholders or advice
           text in the suggested columns, keyword near the start, no
           duplicate titles.

Exit codes: 0 = all gates pass, 1 = one or more gates failed,
2 = the check could not run (missing file, unreadable data, bad arguments).

Examples:
  python check_report.py report "D:/Work/acme/02_keyword-research/output/report.json" \
      --stage keyword-research --specialist seo-pilot \
      --next-stages content-audit,meta-rewrite,synthesis,none
  python check_report.py meta "D:/Work/acme/04_meta-rewrite/output/meta-rewrite.xlsx"
"""

import argparse
import csv
import json
import os
import re
import sys

SEVERITIES = {"Critical", "High", "Medium", "Low", "Info"}
EFFORTS = {"Low", "Medium", "High"}
STATUSES = {"complete", "partial", "blocked"}
REQUIRED = {
    "stage": str,
    "specialist": str,
    "status": str,
    "findings": list,
    "artifacts": list,
    "next_action_needed": str,
    "blockers": list,
    "summary": str,
}

URL_RE = re.compile(r"^https?://\S+", re.I)
DATE_RE = re.compile(r"\b20\d\d-\d\d-\d\d\b")
API_RE = re.compile(
    r"\bAPI\b|Search Console|\bGSC\b|\bGA4\b|Keyword Planner|PageSpeed|CrUX|Google Ads",
    re.I,
)
WIN_ABS_RE = re.compile(r"^[A-Za-z]:[\\/]")

TIMELINE_PATTERNS = [
    r"\bweek\s*\d+\b",
    r"\bday\s*\d+\b",
    r"\bmonth\s*\d+\b",
    r"\bQ[1-4]\b",
    r"\bwithin\s+(?:\d+|a|one|two|three)\s+(?:day|week|month|quarter)s?\b",
    r"\b(?:next|this)\s+(?:week|month|quarter|sprint)\b",
    r"\bby\s+(?:the\s+)?end\s+of\b",
    r"\bby\s+(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?"
    r"|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b",
    r"\bin\s+progress\b",
    r"\bwill\s+be\s+done\b",
    r"\b\d+\s*[-\u2013]\s*\d+\s+(?:days|weeks|months)\b",
]
TIMELINE_RE = re.compile("|".join(TIMELINE_PATTERNS), re.I)

# The team never changes a site itself: flag claims that it did or will.
IMPLEMENTED_RE = re.compile(
    r"\b(?:I|we)\s+(?:have\s+|will\s+|'ve\s+|'ll\s+)?"
    r"(?:updated|changed|deployed|published|edited|pushed|implemented|fixed|added|removed)\b"
    r"|\bwill\s+(?:deploy|publish|push|implement)\b",
    re.I,
)
PLACEHOLDER_RE = re.compile(r"\[[A-Z][A-Za-z /_-]{2,}\]|\bTBD\b|\bTODO\b|\bXXX\b|\blorem ipsum\b", re.I)
VAGUE_RE = re.compile(
    r"^\s*(?:fix|improve|optimi[sz]e|update|review|check|address|look into)"
    r"(?:\s+(?:it|this|these|them|the issue|issues))?\s*\.?\s*$",
    re.I,
)
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])")
EVIDENCE_SEPARATORS = (" (", " \u2014 ", " \u2013 ", " - ", ", ", " | ", ": ", ";", ". ", ")", " ", "\n")
WIN_PATH_FIND = re.compile(r"(?<![\w/\\])[A-Za-z]:[\\/]")
POSIX_PATH_FIND = re.compile(r"(?<![\w:/.])/[^\s;,)]+")
URL_FIND = re.compile(r"https?://[^\s;,)\]]+", re.I)
RELATIVE_RE = re.compile(r"^[\w.-]+[\\/][\w.-]")


class Result:
    def __init__(self):
        self.failures = []
        self.warnings = []

    def fail(self, where, msg):
        self.failures.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")

    @property
    def passed(self):
        return not self.failures


def is_abs_path(text):
    return bool(WIN_ABS_RE.match(text)) or text.startswith("/")


def existing_path_prefix(text):
    """Return the existing path at the start of `text`, if any.

    Evidence is often "<path> (<what it shows>)", and paths can contain
    spaces, so try the whole string first, then each prefix that ends right
    before a common separator.
    """
    candidates = [text.strip()]
    for sep in EVIDENCE_SEPARATORS:
        idx = text.find(sep)
        while idx != -1:
            candidates.append(text[:idx].strip())
            idx = text.find(sep, idx + 1)
    for cand in sorted(set(candidates), key=len, reverse=True):
        if cand and os.path.exists(cand):
            return cand
    return None


def check_evidence(text, check_paths):
    """Return a list of problems with one finding's evidence (empty = valid).

    Evidence is often a note with numbers plus the file or URL that holds
    them ("office removals london 5,920 impr; ... File: D:/x/gsc.json"). It is
    valid when it contains at least one checkable reference (an existing
    absolute file path, a URL, or an API reference with a YYYY-MM-DD date)
    and every Windows file path it cites exists. Site paths such as
    "/services/" are descriptive and not checked as files.
    """
    text = text.strip()
    if not text:
        return ["missing evidence"]
    refs, problems = 0, []
    refs += len(URL_FIND.findall(text))
    for m in WIN_PATH_FIND.finditer(text):
        tail = text[m.start():]
        if not check_paths or existing_path_prefix(tail):
            refs += 1
        else:
            problems.append(f"path does not exist: {tail[:120]}")
    if check_paths:
        for m in POSIX_PATH_FIND.finditer(text):
            if existing_path_prefix(text[m.start():]):
                refs += 1
    if API_RE.search(text) and DATE_RE.search(text):
        refs += 1
    if refs == 0 and not problems:
        if API_RE.search(text):
            problems.append(f"API reference has no date (YYYY-MM-DD): {text[:120]}")
        elif RELATIVE_RE.match(text):
            problems.append(f"relative path (must be absolute): {text[:120]}")
        else:
            problems.append(f"not an absolute path, URL, or dated API reference: {text[:120]}")
    return problems


def count_sentences(text):
    return len([s for s in SENTENCE_SPLIT_RE.split(text.strip()) if s.strip()])


def check_report(path, stage=None, specialist=None, next_stages=None, check_paths=True):
    res = Result()
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    try:
        with open(path, encoding="utf-8-sig") as fh:
            data = json.load(fh)
    except json.JSONDecodeError as exc:
        res.fail("structure", f"not valid JSON ({exc})")
        return res
    if not isinstance(data, dict):
        res.fail("structure", "top level must be a JSON object")
        return res

    for field, ftype in REQUIRED.items():
        if field not in data:
            res.fail("structure", f"missing field '{field}'")
        elif not isinstance(data[field], ftype):
            res.fail("structure", f"'{field}' must be {ftype.__name__}")
    if res.failures:
        return res

    if data["status"] not in STATUSES:
        res.fail("status", f"'{data['status']}' is not one of {sorted(STATUSES)}")
    if stage and data["stage"] != stage:
        res.fail("stage", f"is '{data['stage']}', expected '{stage}'")
    if specialist and data["specialist"] != specialist:
        res.fail("specialist", f"is '{data['specialist']}', expected '{specialist}'")
    if data["status"] == "blocked" and not data["blockers"]:
        res.fail("blockers", "status is 'blocked' but no blocker is listed")
    if data["status"] == "complete" and not data["findings"]:
        res.warn("findings", "status is 'complete' but there are no findings")

    nxt = data["next_action_needed"].strip()
    if not nxt:
        res.fail("next_action_needed", "is empty")
    elif next_stages:
        lead = re.split(r"\s+[\u2014\u2013-]\s+|:|\s\(", nxt, maxsplit=1)[0].strip().lower()
        if lead not in next_stages:
            res.fail("next_action_needed", f"'{lead}' is not a valid next stage {sorted(next_stages)}")

    summary = data["summary"].strip()
    n = count_sentences(summary) if summary else 0
    if n == 0:
        res.fail("summary", "is empty")
    elif n > 3:
        res.fail("summary", f"has {n} sentences (max 3)")

    for i, f in enumerate(data["findings"]):
        where = f"findings[{i}]"
        if not isinstance(f, dict):
            res.fail(where, "must be an object")
            continue
        title = str(f.get("title", "")).strip()
        if title:
            where = f"findings[{i}] '{title[:50]}'"
        else:
            res.fail(where, "missing title")
        if f.get("severity") not in SEVERITIES:
            res.fail(where, f"severity '{f.get('severity')}' is not one of {sorted(SEVERITIES)}")
        if f.get("effort") not in EFFORTS:
            res.fail(where, f"effort '{f.get('effort')}' is not one of {sorted(EFFORTS)}")
        rec = str(f.get("recommendation", "")).strip()
        if not rec:
            res.fail(where, "missing recommendation")
        elif VAGUE_RE.match(rec) or len(rec) < 25:
            res.fail(where, f"recommendation is too vague: '{rec}'")
        evidence = f.get("evidence")
        if isinstance(evidence, list):
            items = [str(e) for e in evidence if str(e).strip()]
        elif isinstance(evidence, str):
            items = [evidence]
        else:
            items = []
        if not items:
            res.fail(where, "missing evidence")
        for item in items:
            for reason in check_evidence(item, check_paths):
                res.fail(where, f"evidence {reason}")
        for field in ("title", "recommendation"):
            text = str(f.get(field, ""))
            m = PLACEHOLDER_RE.search(text)
            if m:
                res.fail(where, f"placeholder text in {field}: '{m.group(0)}'")

    for i, art in enumerate(data["artifacts"]):
        where = f"artifacts[{i}]"
        if not isinstance(art, str) or not art.strip():
            res.fail(where, "must be a non-empty path")
        elif not is_abs_path(art.strip()):
            res.fail(where, f"must be an absolute path: {art}")
        elif check_paths and not os.path.exists(art.strip()):
            res.fail(where, f"does not exist: {art}")

    texts = [("summary", summary), ("next_action_needed", nxt)]
    for i, f in enumerate(data["findings"]):
        if isinstance(f, dict):
            texts += [(f"findings[{i}].{k}", str(f.get(k, ""))) for k in ("title", "recommendation")]
    for where, text in texts:
        m = TIMELINE_RE.search(text)
        if m:
            res.fail(where, f"timeline language (report-only uses priority, not dates): '{m.group(0)}'")
        m = IMPLEMENTED_RE.search(text)
        if m:
            res.fail(where, f"claims the team changed something (report-only): '{m.group(0)}'")
    return res


# ---------------------------------------------------------------- meta sheets

def read_sheets(path, sheet=None):
    """[(sheet name, rows)] for every sheet (one for .csv, or only `sheet` if given)."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".csv":
        with open(path, encoding="utf-8-sig", newline="") as fh:
            return [("csv", [list(r) for r in csv.reader(fh)])]
    if ext in (".xlsx", ".xlsm"):
        try:
            import openpyxl
        except ImportError as exc:
            raise RuntimeError("openpyxl is needed for .xlsx files (pip install openpyxl)") from exc
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        try:
            sheets = [wb[sheet]] if sheet else wb.worksheets
            return [(ws.title, [["" if c is None else str(c) for c in row] for row in ws.iter_rows(values_only=True)])
                    for ws in sheets]
        finally:
            wb.close()
    raise RuntimeError(f"unsupported file type '{ext}' (use .xlsx or .csv)")


def find_col(headers, explicit, pattern):
    # A header cell is short; long cells are data ("Rewrite the title, meta and H1 ...").
    lowered = [h.strip().lower() if len(h.strip()) <= 60 else "" for h in headers]
    if explicit:
        if explicit.strip().lower() in lowered:
            return lowered.index(explicit.strip().lower())
        return None
    rx = re.compile(pattern, re.I)
    for i, h in enumerate(lowered):
        if rx.search(h):
            return i
    return None


URL_HEAD = r"\burl\b|\bpage\b|\bpath\b"
TITLE_HEAD = r"(suggest|rewrit|new|propos|recommend|optimi).*title"
META_HEAD = r"(suggest|rewrit|new|propos|recommend|optimi).*(meta|description)"
KEYWORD_HEAD = r"(primary|target|focus|main).*keyword"


def check_meta(path, sheet=None, url_col=None, title_col=None, meta_col=None, keyword_col=None,
               title_min=50, title_max=60, meta_min=150, meta_max=160):
    """Check every sheet that has a URL + suggested title + suggested meta header row."""
    res = Result()
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    total, found = 0, []
    for name, rows in read_sheets(path, sheet):
        header_idx = None
        for i, row in enumerate(rows[:15]):
            cols = (find_col(row, url_col, URL_HEAD), find_col(row, title_col, TITLE_HEAD),
                    find_col(row, meta_col, META_HEAD))
            # Three different header cells: one data cell such as "optimise page (title, meta, ...)"
            # can match all three patterns, and that row is data, not a header.
            if None not in cols and len(set(cols)) == 3:
                header_idx = i
                break
        if header_idx is None:
            continue
        found.append(name)
        total += _check_meta_rows(res, name, rows, header_idx, url_col, title_col, meta_col, keyword_col,
                                  title_min, title_max, meta_min, meta_max)
    if not found:
        raise RuntimeError(
            "no sheet has a header row with URL, suggested title and suggested meta columns. "
            "Name them with --url-col, --title-col and --meta-col.")
    if total == 0:
        res.fail("sheet", "no data rows with a URL")
    return res, total


def _check_meta_rows(res, name, rows, header_idx, url_col, title_col, meta_col, keyword_col,
                     title_min, title_max, meta_min, meta_max):
    headers = rows[header_idx]
    ui = find_col(headers, url_col, URL_HEAD)
    ti = find_col(headers, title_col, TITLE_HEAD)
    mi = find_col(headers, meta_col, META_HEAD)
    ki = find_col(headers, keyword_col, KEYWORD_HEAD)
    prefix = "" if name == "csv" else f"[{name}] "
    advice_re = re.compile(r"^\s*(add|rewrite|update|include|consider|use|change|improve)\b", re.I)
    dash_re = re.compile("[\u2014\u2013]|--")
    seen_titles = {}
    checked = 0
    for r, row in enumerate(rows[header_idx + 1:], start=header_idx + 2):
        cell = lambda i: (row[i] if i is not None and i < len(row) else "").strip()  # noqa: E731
        url = cell(ui)
        if not url:
            continue
        checked += 1
        where = f"{prefix}row {r} {url}"
        title, meta = cell(ti), cell(mi)
        if "/homepage" in url.lower():
            res.fail(where, "homepage must be written as '/', not '/homepage/'")
        for label, text, lo, hi in (("title", title, title_min, title_max), ("meta", meta, meta_min, meta_max)):
            if not text:
                res.fail(where, f"suggested {label} is empty")
                continue
            if not lo <= len(text) <= hi:
                res.fail(where, f"{label} is {len(text)} chars (must be {lo}-{hi})")
            if dash_re.search(text):
                res.fail(where, f"{label} contains a dash (use | instead)")
            m = PLACEHOLDER_RE.search(text)
            if m:
                res.fail(where, f"{label} contains placeholder '{m.group(0)}'")
            if advice_re.match(text):
                res.fail(where, f"{label} is advice, not the actual text: '{text[:40]}'")
        if title:
            key = title.lower()
            if key in seen_titles:
                res.fail(where, f"duplicate title (same as row {seen_titles[key]})")
            seen_titles.setdefault(key, r)
        kw = cell(ki).lower()
        if kw:
            if title and (kw not in title.lower() or title.lower().index(kw) > 25):
                res.fail(where, f"title does not start with the keyword '{kw}'")
            if meta and (kw not in meta.lower() or meta.lower().index(kw) > 60):
                res.fail(where, f"meta does not lead with the keyword '{kw}'")
    return checked


# ---------------------------------------------------------------------- CLI

def print_result(res, label, as_json):
    if as_json:
        print(json.dumps({"check": label, "passed": res.passed,
                          "failures": res.failures, "warnings": res.warnings}, indent=2))
        return
    print(f"{'PASS' if res.passed else 'FAIL'}: {label}")
    for f in res.failures:
        print(f"  FAIL  {f}")
    for w in res.warnings:
        print(f"  WARN  {w}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    rp = sub.add_parser("report", help="validate a stage report JSON")
    rp.add_argument("path")
    rp.add_argument("--stage", help="expected stage name")
    rp.add_argument("--specialist", help="expected specialist/profile name")
    rp.add_argument("--next-stages", help="comma-separated list of valid next_action_needed values")
    rp.add_argument("--no-path-check", action="store_true", help="do not check that paths exist")
    rp.add_argument("--json", action="store_true", help="machine-readable output")

    mp = sub.add_parser("meta", help="validate a title/meta rewrite sheet (.xlsx/.csv)")
    mp.add_argument("path")
    mp.add_argument("--sheet")
    mp.add_argument("--url-col")
    mp.add_argument("--title-col")
    mp.add_argument("--meta-col")
    mp.add_argument("--keyword-col")
    mp.add_argument("--title-min", type=int, default=50)
    mp.add_argument("--title-max", type=int, default=60)
    mp.add_argument("--meta-min", type=int, default=150)
    mp.add_argument("--meta-max", type=int, default=160)
    mp.add_argument("--json", action="store_true")

    args = ap.parse_args(argv)
    try:
        if args.cmd == "report":
            nxt = {s.strip().lower() for s in args.next_stages.split(",")} if args.next_stages else None
            res = check_report(args.path, args.stage, args.specialist, nxt, not args.no_path_check)
            print_result(res, args.path, args.json)
        else:
            res, n = check_meta(args.path, args.sheet, args.url_col, args.title_col, args.meta_col,
                                args.keyword_col, args.title_min, args.title_max, args.meta_min, args.meta_max)
            print_result(res, f"{args.path} ({n} rows)", args.json)
    except FileNotFoundError as exc:
        print(f"ERROR: file not found: {exc}", file=sys.stderr)
        return 2
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 0 if res.passed else 1


if __name__ == "__main__":
    sys.exit(main())
