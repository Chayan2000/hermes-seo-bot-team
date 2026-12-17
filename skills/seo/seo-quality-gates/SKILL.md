---
name: seo-quality-gates
description: "Validates specialist output against quality gates."
author: Chayan Sarkar
license: MIT
---

# SEO Quality Gates

Auto-checked by the coordinator before presenting any specialist output to the user.

## Gates

Run every gate on the report JSON file named in the specialist's chat handoff (`<working folder>\<specialist>\<stage>-report.json`), not on the chat message.

### 1. Structure Gate
- The handoff names an absolute path to the report file, and the file exists
- The handoff itself is short plain text: no pasted JSON, code blocks or file contents
- The report file is valid JSON
- Required fields: `stage`, `specialist`, `status`, `findings`, `artifacts`, `next_action_needed`, `blockers`, `summary`
- `findings` array, `artifacts` array of paths, `blockers` array
- `severity` ∈ {Critical, High, Medium, Low, Info}

### 2. Evidence Gate
- Every finding has `evidence` field with file/artifact path OR URL OR API response reference
- Local paths are absolute and exist (coordinator verifies); URL is reachable (coordinator spot-checks)
- API evidence: note endpoint and date (e.g., "GSC Search Analytics API, 2026-12-10")
- No findings without evidence

### 3. Completeness Gate
- `next_action_needed` maps to valid workflow stage
- `stage` matches assigned specialist's role
- `status` ∈ {complete, partial, blocked}

### 4. No-Hallucination Gate
- No claims without evidence paths
- No invented metrics, scores, or tool outputs
- All numbers traceable to artifacts or API responses

### 5. Actionability Gate
- Each finding has specific `recommendation`
- `effort` ∈ {Low, Medium, High}
- `summary` is 1-3 sentences, no fluff

## Scripted Check (`scripts/check_report.py`)

Gates 1, 2, 3 and 5, the report-only timeline/implementation checks and the deliverable title/meta table are automated. The script uses only the standard library; `.xlsx` needs `openpyxl`.

```
python <this skill's folder>/scripts/check_report.py report "<report.json>" --stage <stage> --specialist <profile> --next-stages <a>,<b>,none
python <this skill's folder>/scripts/check_report.py meta "<sheet.xlsx or .csv>"
```

- Exit 0 = PASS, 1 = FAIL (one line per problem), 2 = could not run (missing file, unknown columns).
- `meta` defaults: title 50-60, meta 150-160 characters, no dashes; change with `--title-min/--title-max/--meta-min/--meta-max`. Columns are auto-detected ("Suggested Title", "Suggested Meta", "URL", "Primary Keyword"); name them with `--title-col` etc. if detection fails.
- The script cannot judge Gate 4 (are the numbers real?) or whether the evidence actually supports the finding: still review those by reading.

## Coordinator Usage

```python
load skill_view(name="seo-quality-gates")
output = read_json(path_from_handoff)
if not structure_gate(output): return "Structure gate failed: " + errors
if not evidence_gate(output): return "Evidence gate failed: " + missing_evidence
# ... all pass → present to user
```

## Failed Gate Response

```
@specialist Quality gate failed: [gate name]
Issues:
- [specific issue 1]
- [specific issue 2]
Fix the report file and post a new handoff.
```

Specialist must fix and resend — no proceeding until all gates pass.

## Report-Only Mode Gate
When user specifies report-only mode (no implementation):
- Verify `severity` uses only Critical/High/Medium/Low/Info (no timeline language)
- Verify `next_action_needed` contains "why" rationale, not implementation steps
- Verify `recommendation` is specific and actionable for client/manager decision-making
- Verify all findings include plain-language business impact

## Deliverable Quality Gate (Page-Level Reports)
Before saving ANY Excel or Word report, run a code-level validation pass in the same cell that builds the file. This gate catches errors the user should never have to report:

| Check | Rule | Action on Fail |
|---|---|---|
| Meta title length | Suggested title must be 20–60 chars | Rewrite to fit before saving |
| Meta description length | Suggested meta must be 100–160 chars | Trim or expand before saving |
| Keyword in priority pages | Primary keyword present in title or meta for Critical/High pages | Add keyword before saving |
| URL paths | No `/homepage/` — homepage is `/` | Fix slug derivation |
| No placeholder text | No `[Page Service Name]`, `[CHECK]`, `TBD`, or `N/A` in suggested columns | Fill or remove before saving |
| Complete not advisory | No "add X schema" or "rewrite title" in suggested columns — must contain the actual text/JSON-LD | Provide complete content before saving |

**Gate must pass before `wb.save()` or `doc.save()`.** If it fails, fix and retry in the same cell — do not deliver a file and wait for the user to find the error.
