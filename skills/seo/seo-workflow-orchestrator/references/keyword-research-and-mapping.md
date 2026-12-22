# Keyword Research + Keyword-to-URL Mapping Workflow

Custom 2-stage workflow for: "find the keywords to target for our main services (<city>/<country>), group by search intent, map each to an existing page or say a new page is needed."

## Stages
1. **seo-researcher (`keyword-research`)**: services from the live site; keywords per market (city vs country kept separate); intent per keyword; sitemap crawl of EVERY indexable URL with title + H1 (also catch nav-linked URLs missing from the sitemap); GSC query-level, page-level and query x page pulls; candidates without data marked `unverified`. Gap signals only, not final mapping.
2. **seo-writer (`keyword-mapping`)**: one primary URL per keyword (existing page, or new page with slug + type), one-line reason tied to intent and the page's live title/H1/content, owner vs non-owner for overlapping pages, priority, hand review of top rows.

If the user names only a working folder, propose `<working folder>/reports` as the reports folder in the plan. Deliverables: Excel keyword map (one row per keyword) + short Word summary.

## Data the researcher must pull up front
- GSC **query x page** (dimensions=query,page) as well as query-only and page-only pulls. Page-level averages are NOT per-query positions; using them produced a false "two pages both rank for the lead keyword" claim and a false cannibalisation story that had to be withdrawn in both stages.
- Give the query x page file to the writer so mapping uses which URL actually ranks for each query, not text matching.
- State the row cap (e.g. 1,000) in blockers; absence of a URL is a signal, not proof. If dedicated service pages have no query x page rows, check their page-level impressions before saying "no data": small impressions mean indexed but barely visible. Flag an index/ranking check for tech-auditor and offer it to the user; do not assign it unprompted.

## Mapping-sheet rules
- Priority must account for intent: donation, charity, informational and intent-mismatch terms are capped at Low even with huge impressions. A rule scoring impressions alone mis-rates them Critical.
- Count new pages as distinct slugs, not flagged keywords (two keywords can share one guide). Put towns outside the target city under the country market. Slugs: lowercase, hyphens, no spaces.
- Include a `Hand-reviewed (Y/N)` column; hand-check at least the top 30 rows by impressions and say plainly that other rows were rule-assigned.
- Recommendations are options for the client to decide (report-only), never instructions such as "implement 301s".
- Keep the source beside each metric; volume/KD/CPC stay `unverified` without a keyword tool; never invent them.

## Optional Stage 3: content audit (seo-writer, `content-audit`)
Brief: audit ALL indexable URLs (keyword-owning pages first); per page record live title/meta/H1, the Stage 2 keyword owned, intent fit, E-E-A-T signals (named authors, credentials, case studies, accreditations, licence/company details, sources), content gaps, priority, and exact suggested title (50-60 chars), meta (150-160 chars), H1 starting with the primary keyword, no dashes. Cover cross-page issues already found (conflicting prices, duplicate titles) without repeating mapping findings. Options-for-client wording; consistency script run on JSON/Excel/md. Offer it as the next stage after mapping; the original keyword ask is already answered by Stages 1-2, so also offer "compile final deliverables" as the alternative.

## Final compile (coordinator)
- Build from the three stage files with one script saved in the scratch dir and run with the system `python` (it has python-docx and openpyxl; the execute_code kernel may not). Assert counts (keywords, market split, pages, new slugs, priority splits) before saving.
- Deliverables in `<reports>`: one master .xlsx (Summary, Keyword map, Overlap clusters, New pages, Page audit, Findings, Limits and open items) and one shareable .docx (summary + 5 priority actions with why/effort, keywords by intent, ownership, new pages, Critical/High page detail, trust findings, limits, evidence paths). Nothing else in the folder.
- Findings sheet = consolidated, not concatenated: merge the same issue raised in several stages via a manual group map (primary finding + secondary recommendations), severity = highest across members, a "Raised in" column, then sort by priority.
- Quote every number in the summary from the data, with its source dimension; reread both files after saving and grep for timeline words and stray `nan`/`None`. Say plainly that Word layout was not visually previewed if no renderer exists.
- Disclose any correction the coordinator makes at compile time (e.g. a claim that page-level data contradicts) in the reply and in the Limits sheet.

## Coordinator check
Run the Independent Re-Verification Gate (seo-quality-gates, gate 6) on both stages, including Excel-vs-JSON consistency. Hold the next stage while corrections are outstanding even if the user says "continue".
