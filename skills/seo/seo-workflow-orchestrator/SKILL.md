---
name: seo-workflow-orchestrator
description: "Orchestrates multi-stage SEO workflows with checkpoints."
author: Chayan Sarkar
license: MIT
---

# SEO Workflow Orchestrator

This skill is loaded by the **seo-coordinator** bot to manage end-to-end SEO workflows with enforced human checkpoints.

## Core Principle

**NEVER proceed to the next stage without explicit user approval.**
Each stage produces a structured artifact → coordinator presents it → user says "continue" / "approved" / gives feedback → next stage.

## Report-Only Mode (User Directive)

**The coordinator and all specialists produce ANALYSIS, RESEARCH, AND REPORTS ONLY — NO IMPLEMENTATION.**
- User reviews all reports and shares with client/manager for implementation decisions
- Every deliverable must be easy to understand and shareable (PDF, Word, Excel, plain text)
- **Priority-only severity**: Use Critical/High/Medium/Low/Info — **NO timelines, NO implementation steps**
- Each finding includes: severity (business impact), effort (resource estimate), evidence paths, `next_action_needed` with "why" rationale
- All reports consolidated in a single user-specified folder (e.g., `<reports-root>\<Project> SEO Reports\`)

## Deliverable Formats Required

**Default deliverable formats: Excel (.xlsx) + Word (.docx).** Pick per report: a grid (one row per page, keyword or finding) goes in Excel; a narrative report goes in Word; the master all-stage deliverable comes in both. JSON blocks appear inside these documents only where the content itself is code (e.g., schema markup, meta tag HTML). Do NOT produce standalone .json, .txt, or .pdf files unless the user explicitly requests them. If the user names one format (e.g., "Word only"), use only that.

| Format | When to Use |
|---|---|
| Excel (.xlsx) | Table-heavy reports (page-level audits, keyword maps) and the master deliverable — filters, color-coded priorities |
| Word (.docx) | Narrative reports — prose, tables, code blocks where needed — and the master deliverable |
| PDF | Only if user requests client-ready non-editable format |
| Plain text (.txt) | Only if user explicitly requests |
| JSON (standalone) | Only if user explicitly requests raw structured data |

Specialist JSON (for quality gates) and working files stay in the scratch/project working folder, never in the reports folder.

**Folder hygiene:** The reports folder must contain ONLY the formats the user specified. Remove any .json, .txt, .py, .pdf, or test files if the user has said "Word only" or "recommended format only".

## Workflow Templates

### 1. Full Site Audit (Sequential)
```
Stage 1: tech-auditor → seo-technical + seo-audit (crawl)
Stage 2: seo-researcher → seo-cluster + keyword-intent-mapping
Stage 3: seo-writer → seo-content (E-E-A-T audit)
Stage 4: cro-specialist → conversion-impact (CRO review)
Stage 5: digital-pr → seo-backlinks + ethical-digital-pr
Stage 6: coordinator → synthesis report + deliverables (Excel/Word)
```

### 2. Parallel Initial Analysis (New Project Kickoff)
When user provides a new project URL and requests full analysis:
```
Stage 1 (Parallel): All specialists run simultaneously
  - tech-auditor → technical-audit (crawl + schema + CWV)
  - seo-researcher → keyword-research + competitor-gap + GSC/GA4 baseline
  - seo-writer → content-audit + E-E-A-T review
  - cro-specialist → conversion-impact + UX audit
  - digital-pr → backlink-profile + citation-audit + PR angles
Stage 2: coordinator → synthesis + client summary + priority matrix
Stage 3 (Optional): Deep-dive stages based on user approval
```

**When to use**: New project with no prior data; user wants comprehensive baseline before choosing focus areas.
**Pitfall**: Specialists may duplicate work (e.g., both tech-auditor and seo-researcher check GSC). Coordinator must deduplicate in synthesis.

### 3. New Page Launch
```
Stage 1: seo-researcher → seo-content-brief (keyword + competitor gaps)
Stage 2: seo-writer → source-grounded-content (draft)
Stage 3: tech-auditor → seo-schema + seo-technical (pre-publish checks)
Stage 4: coordinator → final QA + handoff package (report-only: the team never publishes)
```

### 4. Content Refresh
```
Stage 1: seo-researcher → seo-drift + seo-content (what changed)
Stage 2: seo-writer → content-refresh-cannibalization (merge/retain/rewrite)
Stage 3: tech-auditor → seo-schema (validate/update structured data)
Stage 4: coordinator → final review
```

### 5. Local SEO Campaign
```
Stage 1: seo-researcher → seo-local + seo-maps (local visibility)
Stage 2: seo-writer → local-business-seo (location content)
Stage 3: tech-auditor → seo-schema (LocalBusiness JSON-LD)
Stage 4: digital-pr → ethical-digital-pr (citations)
Stage 5: coordinator → final report
```

**Pitfalls encountered:**
- **Chrome remote debugging failure** blocks tech-auditor live CWV/schema measurement. Fallback: Screaming Frog (500 URL free tier) + sitemap analysis + manual PageSpeed/GTmetrix checks. Document as "unverified" findings.
- **Evidence paths as URLs**: tech-auditor often uses live URLs (sitemap, page URLs) as evidence. Quality gates must accept both file paths and URLs.
- **User reference documents**: If user provides ranking reports or strategy PDFs, ingest them and reflect in deliverables (baseline rankings, existing strategy alignment).
- **Report-only directive**: User may explicitly forbid implementation. All specialists must produce analysis/research/reports with priority-only severity (no timelines). Coordinator must consolidate all outputs into a single user-specified folder.
- **GSC/GA4 integration**: When user connects both accounts, pull both baselines early and merge into KPI dashboard. GA4 permissions may be partial — plan for failed reports and note as blockers.
- **Priority-only output**: User may request severity without timelines. Ensure all findings use Critical/High/Medium/Low/Info only — strip any timeline language from `next_action_needed` and recommendations.
- **Audit scope must cover ALL pages**: When creating page-level audit reports (meta titles, schema, headings, content gaps), always fetch the full sitemap first and audit every URL — never limit to a "priority subset" unless the user explicitly asks for that. Covering 6 of 32 pages is an incomplete report.
- **Page-level reports require current state + exact fix**: Each finding must show (a) the actual current value extracted live from the page, (b) the specific gap, and (c) the exact suggested fix (code, text, or JSON-LD) — not a general recommendation. Use curl + regex to extract live data from all pages before writing reports. Never write "add Service schema" when you mean the full JSON-LD block.
- **Proactive validation, not reactive fixes**: Run an automated validation pass in the same code cell that builds the report, before saving. Check all character limits, keyword presence on priority pages, and URL path correctness. Fix failures before saving. Do not deliver a file and wait for the user to find errors — that makes the user QA your work instead of using it.
- **Table-heavy reports belong in Excel**: When the core output is a grid (one row per page, per keyword, per finding), produce Excel first. Word is for narrative reports. Converting a Word table to Excel after the fact signals the wrong default was used.
- **Keywords go at the START of meta titles and descriptions**: Primary target keyword in the first 1-3 words of the title; brand at the end. Meta description leads with the keyword, not "We are" or "<Brand> is".
- **Meta title ≤60 chars, meta description ≤160 chars — hard limits**: Any suggested text over these limits is wrong regardless of how well-written it is. Enforce in the validation pass, not as a note.
- **Homepage URL is `/`, not `/homepage/`**: When deriving slugs from site URLs, the homepage slug is empty string; display it as `/`. Never write `/homepage/` as a URL path in any report.
- **Folder hygiene is strict**: After producing deliverables, the reports folder must contain only the user-approved formats. Remove .json, .txt, .py, test_*.docx, and any other non-standard files immediately when user directs "recommended format only".
- **Live page extraction via curl**: When automated browser tools are unavailable, use `curl -s --max-time 10 -L -A 'Mozilla/5.0...'` + Python regex to extract title tags, meta descriptions, H1/H2/H3, and JSON-LD schema blocks from live pages. This works against Cloudflare-protected sites when the browser tool has module errors. Batch all 32 URLs in a loop with 0.3s sleep between requests.

## Pre-Delivery Validation Gate (MANDATORY)

Before saving or presenting ANY report, run an automated validation pass in the same execute_code call that builds the file. Never present a report and wait for the user to find errors.

**For meta title/description audits:**
```python
errors = []
for row in range(2, ws.max_row + 1):
    title = str(ws.cell(row=row, column=COL_REWRITTEN_TITLE).value or '')
    meta = str(ws.cell(row=row, column=COL_REWRITTEN_META).value or '')
    url = str(ws.cell(row=row, column=COL_URL).value or '')
    if len(title) > 60: errors.append(f"Row {row} {url}: title {len(title)} chars OVER 60")
    if len(meta) > 160: errors.append(f"Row {row} {url}: meta {len(meta)} chars OVER 160")
    if len(title) < 20: errors.append(f"Row {row} {url}: title {len(title)} chars too short")
    if len(meta) < 100: errors.append(f"Row {row} {url}: meta {len(meta)} chars too short")
if errors:
    # FIX before saving — do not save with known errors
    raise ValueError('\n'.join(errors))
```

**For keyword presence on priority pages**: check that primary target keywords appear in the rewritten title or meta for high-value pages (homepage, primary service pages, moat pages).

**For URL paths**: the homepage URL is always `/` — never `/homepage/` or any slug. Verify all page URLs match actual site paths before saving.

**Rule**: if any check fails, fix it in the same code cell before calling `wb.save()`. Do not save a file with known errors.

## Coordinator Protocol

When user gives a high-level goal:

1. **Identify** which workflow template matches (or create custom)
2. **Announce** the plan: "I'll run [workflow] in [N] stages. Stage 1: [specialist] does [task]. Shall I start?"
3. **Wait** for user "continue" / "approved"
4. **Assign** stage to specialist via `@mention` in group chat
5. **Receive** the specialist's short handoff and open the `<stage>-report.json` file it names
6. **Run quality gates** (seo-quality-gates) on that file
7. **Present** to user with summary + artifacts
8. **Wait** for user approval
9. **Repeat** for next stage
10. **Compile** final deliverable — user may request Excel, Word, or other formats. Incorporate any user-provided reference documents (ranking reports, strategy docs) into the final package.

## Structured Output Format (MANDATORY)

Every specialist MUST save this JSON structure as `<working folder>\<specialist>\<stage>-report.json` and post only a short plain-text handoff in the chat (format in seo-output-validator). Never paste it into the chat:

```json
{
  "stage": "technical-audit",
  "specialist": "tech-auditor",
  "status": "complete",
  "findings": [
    {
      "title": "Missing canonical tags on 47 pages",
      "severity": "Critical",
      "evidence": "Crawl data: example.com-audit/crawl/canonical-report.json",
      "recommendation": "Add self-referencing canonicals to all indexable pages",
      "effort": "Low"
    }
  ],
  "artifacts": ["example.com-audit/findings/technical.md", "example.com-audit/crawl/"],
  "next_action_needed": "content-audit",
  "blockers": [],
  "summary": "Found 12 Critical, 8 High, 15 Medium issues. Top priority: canonical tags, robots.txt, CWV."
}
```

## Quality Gates (Auto-checked by Coordinator)

Before presenting to user, coordinator verifies:

| Gate | Check |
|---|---|
| Structure | Report file exists and is valid JSON with all required fields |
| Evidence | Every finding references an absolute file path, a URL, or an API reference (endpoint + date) |
| Severity | Only Critical/High/Medium/Low/Info allowed |
| Completeness | `next_action_needed` maps to a valid workflow stage |
| No hallucination | No claims without evidence paths |

**Evidence** can be an absolute local file path (e.g., `<project-folder>\work\crawl\report.json`), a live URL (e.g., `https://example.com/sitemap.xml`), or an API reference with date (e.g., "GSC Search Analytics API, 2026-12-10"). Local paths must be absolute: each bot has its own working directory, so a relative path from one bot does not resolve for the coordinator. Coordinator verifies paths and spot-checks URLs.

If gate fails → coordinator sends back to specialist with specific fix needed.

## Usage

```
# In coordinator's system prompt or when invoked:
load skill_view(name="seo-workflow-orchestrator")
# Then follow the protocol for the requested workflow
```

## Reference Files
- `references/deliverable-creation.md` — Excel/Word structure, folder hygiene, page-level audit format (meta/schema/headings/content gaps), live curl extraction recipe, report-only mode rules
- `references/ranking-report-ingestion.md` — ingesting user-provided ranking xlsx/csv files
- `references/technical-audit-fallbacks.md` — fallback methods when browser/CDP tools are unavailable
