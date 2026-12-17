---
name: seo-writing-stage
description: "Writing stages: content audit, E-E-A-T, content brief, content refresh, title/meta rewrite."
author: Chayan Sarkar
license: MIT
---

# SEO Writing Stage

The method the team's seo-writer used, written for one agent working in stage folders (`seo-pilot-workflow`). Inputs come from earlier stages' `output\` files listed in the stage `CONTEXT.md`; read those files, not your memory of them.

Everything you recommend is **final, ready-to-copy text**: the exact title, the exact meta, the exact H2s, the exact JSON-LD. "Add the keyword to the title" is not a recommendation.

## Title and meta rules (the `meta` gate checks these)

- Title 50-60 characters, meta description 150-160 characters.
- Primary keyword in the first ~25 characters of the title and early in the meta.
- No em/en dashes or `--`: separate with ` | `.
- Unique title per URL. Homepage is `/`, never `/homepage/`.
- No placeholders (`[Brand]`, `TBD`), no advice text in a "suggested" column.
- Brand at the end of the title only if it fits in 60 characters.
- The meta says what the page offers and gives a reason to click (price, speed, proof, location), matching search intent.

## content-audit

1. Pages in scope: from the stage CONTEXT (usually the top pages from `gsc-pages.csv` and the targets in `keyword-map.csv`).
2. For each page fetch the live HTML and record: title, meta, H1, H2s, word count, primary keyword (from the map), internal links in/out, schema types present, last-updated date if shown.
3. Score against the primary keyword's intent: does the page answer it, in the format the SERP rewards (guide, service page, comparison, local page)?
4. E-E-A-T: first-hand experience shown (photos, case details, process), named author or business credentials, contact/NAP, reviews or proof, sources for claims. Note what is missing on each page, specifically.
5. Thin, duplicate or cannibalising pages: recommend keep / improve / merge (name the target URL) / remove from index, with the evidence row.
6. Save `content-audit.csv` (one row per URL) and put the top issues in `report.json`.

## meta-rewrite

1. Pages: every URL in scope (all sitemap pages if the user asks for "every page"). Fetch the sitemap and list them; do not sample.
2. Sheet columns, in this order: `URL | Primary Keyword | Current Title | Current Title Length | Suggested Title | Suggested Title Length | Current Meta | Current Meta Length | Suggested Meta | Suggested Meta Length | Reason`.
3. Primary keyword per URL comes from `keyword-map.csv` when it exists; otherwise from GSC top query for that page; label which.
4. Write every suggestion, compute lengths in code, not by eye.
5. Save as `meta-rewrite.xlsx` in `output\`, run the `meta` gate, fix every FAIL, re-run until PASS.

## content-brief

Writer-ready brief, saved as `content-brief.md` (and `.docx` if the user wants Word):

- Target URL (new or existing), primary keyword, 3-8 secondary keywords, intent, the page format the SERP rewards (with the evidence: what ranks).
- Final title and meta (meta rules above), H1.
- Full H2/H3 outline with 1-2 lines per section on what it must cover and which keywords/questions it answers.
- Questions to answer (from GSC queries, People Also Ask, competitor coverage).
- E-E-A-T requirements: what first-hand proof, author, examples or data the page needs, and which ones the client must supply (mark "client to supply"; never invent case studies, numbers or reviews).
- Internal links: from which existing URLs (with suggested anchor text) and to which.
- Schema: type and a complete JSON-LD block with only facts you have; leave out fields you cannot confirm (opening hours, ratings). Never add self-serving Review/AggregateRating markup to LocalBusiness.
- AI Overview readiness: direct answer early, clear structure, cited facts.
- Word count range based on what ranks, not a fixed number.

## content-refresh

1. Inputs: the declining pages from `gsc-baseline` (with their numbers) and their live HTML.
2. For each page: what changed in the SERP (new competitor format, AI Overview, freshness), what the page lacks against the queries it is losing (query × page data), outdated facts or dates.
3. Recommend exact edits: new title/meta (rules above), sections to add with H2 text and outline, sections to cut or merge, facts to update (with source), internal links to add.
4. Save `content-refresh.md` (per page: evidence → diagnosis → exact changes) and summarise in `report.json`.

## Pitfalls (learned on the team)

- Quantified claims (e.g. "30% faster") must match a source the client gave you; otherwise leave them out or mark "client to confirm".
- Do not propose another page for a term two existing pages already target: fix the cannibalization first.
- Keep competitor material as internal reference only; never reuse their copy or client names.
- The client reads a summary, not a spreadsheet: every finding needs a plain-language "why this matters".
