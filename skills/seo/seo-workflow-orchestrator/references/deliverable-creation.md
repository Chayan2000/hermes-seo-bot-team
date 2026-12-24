# Deliverable Creation Reference

## When to Use
Final stage of any SEO workflow when user requests formatted deliverables (Excel, Word, PDF).

## When to Use Excel vs Word

| Report Type | Format |
|---|---|
| Page-level audits (meta titles, headings, schema, content gaps) | **Excel** — tables scan better in a grid; one row per page; filters and colour-coding work natively |
| Narrative reports (technical audit, strategy, executive summary) | **Word** — prose + tables; use when context and explanation matter more than scanning |
| Master all-stage deliverable | **Both** — Excel for data review, Word for sharing |

**Rule**: if the primary output is a multi-row table (one row per page, one row per keyword, one row per finding), produce it in Excel first. Word is for reports where reading order and narrative context matter. The user explicitly prefers Excel for table-heavy page audits because "it's easy to check".

## Output Folder Structure
**Consolidate ALL reports into a single user-specified folder.** Default structure:

```
<user-folder>/<Project> SEO Reports/
├── <Project>_SEO_Complete_Deliverable.xlsx      ← Master all-stage deliverable
├── <Project>_SEO_Complete_Deliverable.docx      ← Master formatted report
├── <Project>_Technical_Audit_Report.docx        ← Stage 1
├── <Project>_Schema_Markup_Audit.docx           ← Page-level schema (all pages)
├── <Project>_Meta_Titles_Descriptions_Audit.docx ← Page-level meta (all pages)
├── <Project>_Heading_Structure_Audit.docx       ← Page-level H1/H2/H3 (all pages)
└── <Project>_Content_Gaps_Analysis.docx         ← Keywords × pages gap map
```

**Folder hygiene rule**: The reports folder must contain ONLY .docx and .xlsx files unless the user explicitly requests other formats. Remove .json, .txt, .py, test_*.docx, and any interim scratch files before delivering.

**Do NOT mix formats**: JSON files, .txt exports, .pdf, and .py scripts must not accumulate in the reports folder. Produce them in the scratch directory; copy only the user-approved formats to the reports folder.

## Excel Workbook Structure
Standard sheets for Full Site Audit workflow:

| Sheet | Purpose |
|---|---|
| Executive Summary | Company profile, priority matrix, KPI targets |
| Current Rankings | Baseline + historical positions with change column |
| Keyword Universe | All mapped keywords, clustered, prioritized, colored |
| Technical Audit | All findings with severity, status, next actions |
| Content Strategy | Calendar priorities, schema plan, deliverables |
| CRO-UX Audit | Priority areas, findings, verification status |
| Digital PR & Links | Angles, outlets, link targets, outreach status |
| 90-Day Sprint Plan | Phased actions with owners, deps, KPIs |
| Resources & Budget | Hours by discipline, quarterly cadence |
| Competitor Analysis | Mapped competitors with edges, gaps, PR contrasts |
| SERP Features | PAA/snippet opportunities + rich result targets |

## Word Document Structure
Standard sections:
1. Title page + TOC
2. Executive Summary (company, scope, priority matrix, KPIs)
3. Current Rankings Baseline (with insights)
4. Keyword Universe (by cluster)
5. Technical Audit Findings
6. Content Strategy (calendar + schema plan)
7. CRO/UX Audit
8. Digital PR & Link Building
9. 90-Day Sprint Plan (by phase)
10. Resources & Budget
11. Competitor Analysis
12. SERP Feature Opportunities
13. Appendix (evidence files, next steps)

## 3 Core Client PDFs (Quick-Share Format)
When user requests shareable client/manager PDFs (Option A):

| PDF | Content | Priority Focus |
|---|---|---|
| **Executive Summary** | 6 stages complete, sprint greenlit, unique moat, traffic target, keywords mapped, competitors analyzed | Critical priorities across all stages |
| **Baseline & KPI Dashboard** | GSC clicks/impressions/CTR/position, GA4 sessions/organic %, device/geo engagement | High: visibility gaps; Medium: mobile; Low: expansion |
| **Week 1 Sprint Priorities** | 3 critical actions with "why" (homepage fix + schema, moat PR, thought piece) | Critical, High, High |

Each PDF: **1-page, plain language, evidence-referenced, priority-marked only (no timelines).**

## Client Summary Format (1-Page Priority Table)
**Required for every project** — the one document client/manager sees first.

```markdown
# <Project> — Summary for Client/Manager

## Current Situation
- <Key metric 1>
- <Key metric 2>
- <Key metric 3>

## Five Priority Actions (No Timeline)
| Priority | Action | Why It Matters | Effort |
|----------|--------|----------------|--------|
| **P1** | <Action> | <Business impact with numbers> | Low/Med/High |
| **P2** | <Action> | <Business impact with numbers> | Low/Med/High |
| **P3** | <Action> | <Business impact with numbers> | Low/Med/High |
| **P4** | <Action> | <Business impact with numbers> | Low/Med/High |
| **P5** | <Action> | <Business impact with numbers> | Low/Med/High |

## Projected Impact (P1–P3)
- **Current:** <baseline>
- **After P1–P3:** <projected>
- **Key driver:** <what drives the change>

## Key Message for Client
> "<One-sentence plain-language summary of what to do and why>"
```

**Rules**:
- **No timelines** — only priority ordering (P1–P5)
- **Every action has "Why"** with specific numbers (search volume, CTR, projected clicks)
- **Effort rating** required for each (Low/Medium/High)
- **Evidence-referenced** — link to supporting reports in folder
- **Plain language** — no SEO jargon without explanation

## Color Coding (Excel)
- Critical: Red (#FF4444)
- High: Orange (#FF8C00)
- Medium: Yellow (#FFD700)
- Low: Green (#90EE90)
- Info: Blue (#ADD8E6)

## Key Formulas
- Change column: `=Latest - Baseline` (handle "NA" and "Not ranking")
- Average position: exclude NA/div0 errors
- Conditional formatting on rank columns: 1=green, 2-3=yellow, 4-10=orange

## Incorporating User Reference Documents
If user provides:
- **Ranking reports** → Baseline sheet + Current Rankings sheet
- **Strategy PDFs** → Inform Content Strategy, Technical priorities, Resource allocation
- **Competitor lists** → Merge into Competitor Analysis

## Page-Level Audit Reports (Meta, Schema, Headings, Content Gaps)

These are the most actionable reports for clients. Each must cover **every page on the site** (not a priority subset), showing current state + exact fix per page.

### Required Structure Per Page
Every row/section must include:
1. **Current value** — live-extracted from the page (title, meta, H1, schema blocks, etc.)
2. **Issue** — specific gap (e.g., "Title too long (74 chars)", "Missing target keyword", "H1 absent")
3. **Priority** — Critical / High / Medium / Low (no timelines)
4. **Exact suggested fix** — the precise text, tag, or JSON-LD to replace/add

### Standard Page-Level Report Types
| Report | Columns | Evidence Method |
|---|---|---|
| Meta Titles & Descriptions | URL, Current Title, Title Length, Title Issue, Current Meta, Meta Length, Meta Issue, Priority, Suggested Title (50-60 chars), Suggested Meta (150-160 chars), Target Keywords | curl + `<title>` regex + `<meta name="description">` regex |
| Heading Structure | URL, Current H1, H1 Issue, Current H2s (first 3), H2 Issue, H3 Count, Priority, Suggested H1 & Key H2s | curl + H1/H2/H3 regex |
| Schema Markup | URL, Current Schema Types, Missing Schema, Priority, Suggested JSON-LD (copy-paste ready) | curl + `<script type="application/ld+json">` regex |
| Content Gaps | Cluster, Keyword, Volume, Target Page, In Title?, In H1?, Gap Type, Priority, Recommended Content Action | curl + keyword presence check |

### Hard Character Limits (enforced, not advisory)
- **Meta title**: ≤60 chars. Titles >60 chars are truncated by Google — the fix is mandatory, not medium/low priority.
- **Meta description**: ≤160 chars. Descriptions >160 are auto-truncated — always trim before saving.
- Both limits apply to REWRITTEN (suggested) text. If a suggested title or meta exceeds the limit, shorten it before including it in the report.

### Keyword Placement Rule
- **Keywords at the START** of meta titles and descriptions, not buried at the end. The primary target keyword should appear in the first 1-3 words of the title, and in the first sentence of the meta description.
- Brand name goes at the **end** of the title (e.g., `Commercial Roof Repair | Example Roofing Co`), not at the start.
- Write naturally — do not keyword-stuff, but do not bury the keyword after a generic opener.

### Suggested Fixes Must Be Complete, Not Advisory
- Every suggested title, meta, H1, H2, and JSON-LD block must be **complete and copy-paste ready** — the exact text or code the developer will implement, not a direction like "add target keyword" or "improve meta description".
- For schema: provide the **full JSON-LD block** (not just the missing @type name). The developer should be able to copy it directly into a `<script type="application/ld+json">` tag.
- For headings: provide the **exact rewritten H1 text** and numbered list of H2s in order.
- Do not write "add Service schema here" — write the Service schema.

### URL Paths in Reports
- The site homepage is always `/` — never `/homepage/`, `/home/`, or any slug.
- All page URLs in reports must match actual site paths. Validate against the sitemap before writing rows.
- Slugs are derived by stripping `https://www.example.com/` and trailing `/` — the slug for the homepage is the empty string, displayed as `/`.

### Live Extraction via curl (Fallback when browser tool unavailable)
```python
import subprocess, re, time

def fetch_page(url):
    r = subprocess.run(
        ['curl', '-s', '--max-time', '10', '-L',
         '-A', 'Mozilla/5.0 (compatible; SEO-audit)',
         url],
        capture_output=True, text=True
    )
    return r.stdout

# Extract title
title = re.search(r'<title[^>]*>(.*?)</title>', html, re.DOTALL)
# Extract meta description
meta = re.search(r'<meta\s+name=["\']description["\']\s+content=["\'](["\'])', html, re.DOTALL | re.IGNORECASE)
# Extract headings
h1s = re.findall(r'<h1[^>]*>(.*?)</h1>', html, re.DOTALL | re.IGNORECASE)
# Extract JSON-LD schema
schemas = re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html, re.DOTALL | re.IGNORECASE)
```
- Use an honest audit User-Agent, not one that claims to be a browser. If the site returns a 403 or a "Checking your browser" page, say so and ask the user to allow the audit or supply a crawl export; do not try to get around the block
- Batch all pages in a loop with `time.sleep(0.3)` between requests
- If `len(html) < 500`, mark the page as "BLOCKED/TIMEOUT" — do not skip it
- Fetch sitemap first to get the definitive URL list: `curl https://example.com/page-sitemap.xml` then parse `<loc>` tags

### Word Document Format for Page-Level Reports
- **Format**: Word (.docx) with embedded tables — NOT JSON files
- **JSON blocks**: Only where the content itself is JSON (e.g., suggested schema JSON-LD). Never wrap the whole report in JSON.
- **Code blocks**: Use `Courier New` or monospace in a shaded table cell for schema JSON-LD and meta tag HTML
- **Priority key table**: Include at top of every report (Critical=red, High=orange, Medium=yellow, Low=green)
- **Summary row**: Include totals (pages audited, issues found by priority) before the detail table
- **Why This Matters** section: One paragraph at the top in plain language explaining the business impact

## When the user asks to "share what to implement" (not just recommendations)
A client summary with P1-P5 reasoning is not implementable on its own — a row like "Publish new titles/descriptions for all 20 pages" tells the user THAT something should happen, not WHAT to paste. When the user pushes back with "don't just suggest, share what to implement" or "put it all in the sheet", add a dedicated **implementation tab** to the existing deliverable (not a new file, not a chat wall of text): minimal columns only — URL, the exact new value(s) to paste (title, meta, heading text, JSON-LD), and the length/validation columns — with every reasoning/current-state/why column stripped out. Name the tab for the priority it belongs to (e.g. "P1 Titles & Metas") and put it first so it's the first thing opened. Keep the full reasoning version as a separate tab/file for context. Re-run the relevant quality gate (e.g. `meta`) against the new tab before calling it done.

## Excel/Word file locked by the user's own Excel/Word window
Writing to a deliverable the user already opened to review fails with `PermissionError: [Errno 13] Permission denied` on `wb.save(path)` (openpyxl) or the docx equivalent — a `~$<filename>` lock file next to the target confirms this. Do not retry blindly or silently switch to a new filename: ask the user to close the open window, then retry the save once. This is expected mid-review behaviour, not a tool failure.

## Automation Tips
Use `openpyxl` for Excel, `python-docx` for Word. Build data structures from stage JSON outputs, then render. Keep rendering logic separate from data extraction.

## Report-Only Mode Deliverables
When user specifies report-only mode (coordinator and all specialists produce ANALYSIS and REPORTS ONLY — NO IMPLEMENTATION):
- **No implementation steps, no timelines** in any deliverable — use priority (Critical/High/Medium/Low) only
- **Plain language "why this matters"** for each finding in non-technical terms
- **Evidence paths** from audit (live URLs, extracted values, data files)
- **Business impact** stated in plain terms (not SEO jargon)
- **Specific recommended actions with "why" rationale** — exact text/code/JSON-LD per page, never general advice
- **Baseline metrics** (GSC clicks, GA4 sessions, mobile/desktop engagement)
- **Limitations clearly stated** (what couldn’t be measured, why, and what would unblock it)
- **User role**: User reviews deliverables and shares with client/manager for implementation; coordinator never claims an action is "in progress" or "will be done"
