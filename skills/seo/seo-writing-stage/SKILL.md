---
name: seo-writing-stage
description: "Writing stages: content audit, E-E-A-T, content brief, content refresh, title/meta rewrite."
author: Chayan Sarkar
license: MIT
---

# SEO Writing Stage

The method the team's seo-writer used, written for one agent working in stage folders (`seo-pilot-workflow`). Inputs come from earlier stages' `output/` files listed in the stage `CONTEXT.md`; read those files, not your memory of them.

Feature images for posts (made with ChatGPT in the user's Chrome, real logo pasted with `scripts/compose_feature_image.py`): see `references/chatgpt-feature-images.md`.

Everything you recommend is **final, ready-to-copy text**: the exact title, the exact meta, the exact H2s, the exact JSON-LD. "Add the keyword to the title" is not a recommendation.

## Title and meta rules (the `meta` gate checks these)

- Title 50-60 characters, meta description 150-160 characters.
- Primary keyword in the first ~25 characters of the title and early in the meta.
- If the user sets a tighter limit (e.g. strictly under 60 and under 160), check it in your own code: the `meta` gate still passes exactly 60 or 160.
- When the user gives a target keyword list, map each keyword to one main page and check that page's title, meta and H1 for it. Change only pages where it is missing or replaced by a variation. Use it naturally: accept plurals, hyphens and official names, keep the site's spelling, and do not push keywords into dated reports or link text that must match existing sentences. Tell the user which variations you kept and why.
- The title must START with the primary keyword and the meta must LEAD with it (the `meta` gate compares the opening words case-insensitively). So pick the primary keyword as the exact phrase you write first, e.g. title `Garden Chairs | Wood, Metal and Folding Sets Online`, meta `Garden chairs in wood, metal and folding styles...`. If the natural title opens differently, change the sheet's Primary Keyword to the phrase it opens with (a real keyword from the map) instead of forcing awkward wording.
- Write titles/metas as data, then loop in code: assert length ranges and opening-keyword match for every row before saving; metas written with a lead phrase usually overshoot 160, so trim by rewording a clause by hand, never by auto-truncating at a comma (it leaves dangling fragments).
- Do not put unverifiable claims in copy ("fast", "in minutes", "today"); use only what the live page states.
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
5. Save as `meta-rewrite.xlsx` in `output/`, run the `meta` gate, fix every FAIL, re-run until PASS.
6. Check that each current title and meta matches what the business sells, not only its length: a template can describe a different industry and still pass every length rule. On shops, also check that it describes that product: duplicated products keep the short description of the item they were copied from, and the SEO plugin outputs it as the meta (a desk described as a bookcase). Put these rows first.
   For products, use the visible price with its tax wording and assert in code that it equals the live price, handling whole-pound prices as well as decimals. Take sizes and materials from the page or its current description.
   High impressions with very few clicks can mean the wrong intent (people wanting a guide, on a shop page): check the page's queries and do not promise that a new meta will lift clicks.
   Also compare `og:title`, `og:description` and `og:image` with the page topic: a duplicated page keeps the source page's social text and image even when its title and meta are right.
7. Dated report archives (daily/weekly reports, PDF-only pages): follow `references/report-archive-metas.md`.

## alt-text and internal links (ready-to-implement document)

Follow `references/alt-text-and-internal-links.md`; it also covers finding and adding links between existing blogs. After publishing new blogs, offer this, because new posts start with no incoming links. Always: look at each image before describing it, count only body links as existing links, link to the canonical URL, give exact find and replace text, and mark every added sentence so the user can decide on client approval.

## category-page content (shop categories, for client approval)

1. Read what the category sells: crawl all its listing pages, then take sizes, colours and materials from the product pages. Read one or two category pages that already have approved copy for house style, and the delivery page for service claims.
2. Sort the user's keyword list before writing: exact where it reads naturally, a close wording where the exact phrase is ungrammatical ("chairs garden cheap"), and left out where another page should rank for it. Never write "near me" phrases into copy; name the location instead. Forcing the whole list in makes category pages compete with each other.
3. Link to subcategories, products and the quote path. Assert that every link returns 200, does not redirect and is its own canonical, because a quote or category address can redirect or no longer exist. Check that a linked category really contains the products the sentence names.
4. Deliver a client-facing Word file (page URL, title, meta, copy with live links, an approval line per page), paste-ready HTML per page, and an internal keyword map (keyword, exact/close/other page, best page, GSC figures).
5. In the reply, say how many keywords were exact, close and left out, and why, and list the service claims the client should confirm. Publish only after approval.

## location-pages (page plan for regions/cities)

1. Inputs: GSC pages (with live HTTP status per URL), the keyword map, any broken-links sheet. Fetch the live sitemap and the existing hub pages (title, meta, H1, H2s, canonical, word count) first: do not plan a page that already exists under another URL pattern, and flag two URLs with the same H1/keyword as overlapping.
2. One row per page: priority, region, exact URL, action (recreate / new / optimise / merge), primary keyword + volume with source, 3-4 secondary keywords from the map, GSC clicks/impressions/position, title, meta, H1, 5 H2s, and a one-line why. Recreate-first ordering follows past GSC clicks of the deleted URLs; a URL that returned 404 but never had GSC data is `new`, not `recreate`.
3. Where a sub-page's keyword volume is near zero (a few dozen a month at most) and it has no GSC history, decide, do not offer a choice: do not build it, merge the keyword into the existing hub and say why with the numbers. Cross-check each primary keyword in Semrush Keyword Overview (the client's country, in a tab the user is signed in to; a page that returns only the 'Loading...' shell needs a longer wait and one retry) and show Semrush beside Keyword Planner: Keyword Planner groups close variants and can be many times higher, so rank pages by GSC history first, then by the lower figure. Add a `why_this_page_is_in_the_plan` column (past clicks, search demand, or competitor gap) to every row so the user can answer a manager who asks why a low-volume URL is listed. Judge city pages the same way: list the city keyword volumes and recommend skipping when almost none have real demand.
4. Plan only the languages and URL patterns the user asked for. Do not propose second-language pages on your own; if the user says to treat a region like the others, give it the same page set in the main language and drop second-language keywords from the target list (re-run the keyword workbook and report so stages agree).
5. Add competitor references per page (a client-convincing column): run a live Google check for each primary keyword (recipe in seo-research-stage `references/user-chrome-gsc-semrush.md`), classify results as official body / competitor business / guide / forum, and write per row the ranking competitors with rank and URL plus a one-line takeaway. Note whether the client site appears. Where results mostly answer a different meaning of the phrase, say the demand is partly the wrong intent and lower the priority.
6. Also list existing pages whose title/meta fall outside the length rules, with suggested replacements, in a second sheet; run the `meta` gate on a combined sheet (new pages show `(page not live)` as current values).
7. Report anything incidental and risky seen in GSC page data (e.g. personal data in an indexed URL parameter) as its own finding without repeating the personal data.

## blog-plan (posts per week calendar)

1. Inputs: GSC pages and queries (which existing articles earned clicks, and in what format), the keyword master, the live article URLs from the sitemap. Compute the share of article clicks per format (e.g. "How to" posts) from the page data and state it; the user's own hint about a format that worked must be checked against it.
2. Candidate topics: question-style queries from GSC (already ranking positions 9-45 with no dedicated post), plus a location x question grid (cost / how it works / how long / who to choose / rules). Get Keyword Planner volumes (with a connector if one is installed, e.g. `get_historical_metrics`, 20 per call; otherwise ask the user for a Keyword Planner export); a topic with no row is labelled "no Keyword Planner row", never filled with GSC impressions.
3. Informational long-tail volumes are usually tiny: say plainly how many have real volume, how many are very low and how many are 0, and tell the client to judge posts on GSC impressions and clicks to order pages. Treat a huge adjacent term dominated by official sites as a test, not a lead.
4. Order by volume + GSC impressions, with a bonus for the format that worked; assign N posts a week (week, slot). Each row: keyword, location, type, volume, GSC evidence, top-5 Google results where checked (live Google check recipe in seo-research-stage), title, meta, and the exact location/service page it links to.
5. Generate titles/metas in code: title-case the keyword (keep abbreviations uppercase, `Is` capitalised) and try suffix options until 50-60 characters; build the meta as the keyword + `: ` + a pool of short sentences, searching sentence combinations until 150-160. Capitalise place names in the meta lead. Run the `meta` gate on a sheet of every post.
6. Existing articles to refresh go in their own tab ("Existing blogs to update": article URL first, what to add, broken links, new title/meta, calendar rows it completes), not only as an overlap column in the calendar: users look for the article by its own name and cannot find it under a new-topic keyword row. Do not audit their copy unless asked.
7. If the user offers Google Ads data and no matching account can be identified in the chooser, ask once which account; if they say skip, record the skip as an Info finding and continue.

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

## content-writing (write full blog posts from a plan: style audit → brief → write → fact-check)

Always deliver paste-ready files (title, meta, H1, body, internal links, Article + FAQPage JSON-LD, fact-check log). When the user asks to post them, publish them too: on Contentful follow `seo-pilot-workflow` → `references/contentful-check.md` ("Create and publish a new entry"), on WordPress its `references/wordpress-live-edits.md`. If calendar slots marked "refresh existing article" fall inside "the first N", ask whether to take the first N *new* posts or the slots as listed (recommend the new posts). Stages: `content-audit` (site style) → `content-brief` → `content-writing` → `pre-publish-check` (claim-by-claim quote check against saved sources, browser recheck of open items, link/slug/schema QA, final files copied to `deliverables/`; edit only the final copies). Full recipe: `references/blog-post-writing.md`; build the docx/HTML/JSON-LD files with `scripts/build_posts.py` instead of hand-formatting. When the user asks for one combined Word document, build it only from the final copies, place each matching feature image above its CMS fields, start every post on a new page, and render it to PDF once to verify the layout.

Always-on rules:
- Style audit first: fetch every live article (sitemap + blog index page), and measure the template (H1, summary line, byline, H2 style, numbered steps, tables, FAQ markup, closing CTA, spelling convention, outbound links). Weight it by which articles earned GSC clicks, and save a `style-guide.md` the writing stage must follow.
- Compare each article's meta with the line under its H1. If they match, the CMS reuses the summary field as the meta, so the 150-160 meta you write also goes in that field.
- Check the live HTTP status of every link target the plan names before briefing. Planned service pages are often not built yet. Link to live pages, and note the swap to make once the planned page exists.
- Re-pull Keyword Planner for each primary keyword. Calendar volumes go stale, so report any change.
- Keep a fact ledger (`sources.csv`: id, posts, claim, URL, saved copy, excerpt, quote_check). Each row's quote is verified in code against the saved page text (whitespace-normalised). The posts may use only ledger facts. Money, legal or tax topics (YMYL: your money or your life) need an official source for every rule and a "not legal or tax advice" line.
- Never state a price, turnaround or guarantee for the client's service unless the live site shows it. Mark it "client to confirm".
- Every sentence with a specific (fee, rule, product feature, superlative) must match its saved source text; grep the source file while writing and soften anything it does not say, because the pre-publish fact-check otherwise has to rewrite whole paragraphs.
- When the full keyword reads ungrammatically in a title, put a shorter real lead phrase in the Primary Keyword column so the `meta` gate passes with natural wording.

## draft-revision (apply reviewer feedback / add internal links to a client blog .docx)

Editing a local draft document is in scope (it is writing, not publishing). Edit at run level with `python-docx` so formatting survives; `add_hyperlink` in `scripts/build_posts.py` shows how to insert a link.

1. Dump the draft with run boundaries and bold flags; map every feedback row ("Page N, quote") to a paragraph by its text, not by page number.
2. Change ONLY the paragraphs the feedback names when the user says so; keep keyword runs bold. Write a new `_revised.docx` (or `_internal-links.docx`) next to the original, then diff plain text of all blocks against the input to prove nothing else moved.
3. Feedback that says "verify" (prices, address, delivery terms) is checked on the live site, not assumed: product search/listing for prices, sitewide footer or contact page for address, delivery page for terms. Change the copy only if it differs; report "matches live site" with the URL otherwise.
4. Forced exact-match keywords ("garden chairs <city> buyers can..."): rewrite the sentence around the keyword with "in <city>" inserted, keeping it bold; fix plurals the reviewer flags.
5. Internal links: collect candidate targets from the live nav, check each with curl (status + `<title>`), and pick the page whose title matches the anchor's keyword. Link each keyword once, at its first appearance; leave repeats in the closing section unlinked. If no page targets a keyword (404 on obvious slugs), leave it unlinked and report the missing landing page as a gap. Never guess a URL: e.g. `/contact-us/` vs `/contact/`. A 404 page still shows the sitewide footer, so check status codes, not just the visible text.
6. Reply with a table: feedback item or anchor, the change, target URL; plus anything verified as already correct.

## content-refresh

1. Inputs: the declining pages from `gsc-baseline` (with their numbers) and their live HTML.
2. For each page: what changed in the SERP (new competitor format, AI Overview, freshness), what the page lacks against the queries it is losing (query × page data), outdated facts or dates.
3. Recommend exact edits: new title/meta (rules above), sections to add with H2 text and outline, sections to cut or merge, facts to update (with source), internal links to add.
4. Save `content-refresh.md` (per page: evidence → diagnosis → exact changes) and summarise in `report.json`.

When the user asks to update/complete existing articles, deliver the full replacement text, not a list of edits:
1. Group calendar rows by target article (several rows often land on one page) and list the article URLs before writing, so the user can see which pages are meant.
2. Work one article at a time when asked ("one by one"): finish, gate, present, then wait for "go". Use one `content-refresh` stage folder with per-article status in its CONTEXT and `report.json` status `partial` until the last one.
3. Save the live HTML and text first. Keep the URL, the current image and the sections that still work; shorten rather than delete topics the page already covers.
4. Re-pull Keyword Planner with close variants ("sofa cleaning cost" beside "couch cleaning cost"): a variant can beat the planned phrase, so work it into the copy, FAQ and definition.
5. Swap every in-body link that returns 404 for a live page and note the later swap if the planned page is still to be built.
6. Write, fact-check and build as in `references/blog-post-writing.md`, running `scripts/build_posts.py` with `--update` so the Word file says to replace the text and keep the URL and image. Copy finals to `deliverables/article-updates/`.
7. Keep a title that already fits the length rules on a page that earns clicks; change the meta, links and sections instead, and tell the user to note clicks and position before publishing. Say "light edit" only if most of the wording survives.
8. After each article, update its calendar rows in every workbook that carries the calendar (status, date, final title/meta, URL, Word file, image note). Back the workbook up first, assert the overlap URL and old status before writing (the overlap cell can list several URLs, so match the start), then diff all cells to prove only those rows changed. Tell the user to reopen the workbook.
9. Present: live URL, a now/updated table (title, meta, links), what was added, checks done, what the client must confirm, how to paste it, file path, next article.

## article-check (all existing articles: dead links, titles, metas)

Run this before saying "all existing blogs are done": the calendar flags only articles that overlap new topics, so the rest are unchecked.
1. List articles from the sitemap plus the blog index page, save each page's HTML, and record title, meta, H1, H2s, links, feature image (`og:image`, or missing) and GSC clicks in `crawl.json`. Get the HTTP status of every unique link target.
2. For each dead link, extract the full sentence and the heading above it. Write the replacement sentence and the anchor-to-URL pairs, using live targets only. Assert in code that every "current text" is on the saved page and every replacement URL returns 200.
3. Write new titles only where the length is outside 50-60, and new metas where outside 150-160. Read the article's sections first so the meta promises only what the page covers.
4. Grep the copy for delivery promises ("same day", "nationwide", "instantly") and compare them with the homepage; fix any that promise more.
5. Deliver one workbook in `deliverables/`: a `Fix list` tab (page, problem, priority, where, current text, replace with, links to add, why), ordered by clicks, and an `All articles` tab saying what to do for each page. Run the `meta` gate on a separate title/meta sheet, because the fix list lacks the columns it needs. For a sheet with one title and one meta column under other names, pass `--url-col`, `--title-col` and `--meta-col`; exit code 2 means the check did not run, not that it passed.
6. State what was not checked (e.g. the full text was not fact-checked), and offer the fact check: `references/blog-post-writing.md` -> "Fact-check articles that are already live". Start with the article that gets the most clicks.
7. If the user wants the fixes entered in the CMS, follow `seo-pilot-workflow` → `references/contentful-check.md` ("Small fixes inside existing text"): change only the listed sentences and save as unpublished changes. Write each replacement to fit the sentences around it, because the listed text is often only part of a longer paragraph.

## service-page-writing (rebuild a deleted page or write a new location/service page)

One page per stage folder; finish, gate, present, wait for "go". Order pages by past GSC clicks of the deleted URL. When the user says "complete all", stop pausing between pages and use batch mode (below).
0. Ask whether the site has a CMS and check it before writing: a page that returns 404 can still be a published entry there, because the site may have stopped displaying that content type. If it is, recover the full old text including linked sections, check it for useful topics the new page should cover and for claims or links not to repeat, then ask the developer which system serves this page type now. Mark the job as replacing an entry only if the live site reads that CMS; otherwise the page is created in the system that serves it and the old entry is ignored. See `seo-pilot-workflow` → `references/contentful-check.md`.
1. Read the page's row in the page plan (title, meta, H1, outline, overlap note), its GSC clicks/impressions, the related queries, and any rank-tracking report the user has. Re-pull Keyword Planner with variants, including the "free" form.
2. Read every live page and finished draft on the same topic before writing, and compare the planned title with the homepage title too, because a national "<service> <country>" page often repeats the homepage's own target. If they collide, retitle the page, put it on hold and recommend a redirect. Then give each page one job: the service page takes the order, the blog holds the step-by-step guide, the hub explains the topic. Similar pages in one region compete with each other otherwise. Link readers to the right sibling instead of repeating it.
3. Keep the deleted URL exactly, because its search history belongs to that address. If the old copy cannot be recovered, say the text is new.
4. Structure: H1, a two-line offer, any disclosure the service needs (e.g. that the client is not the official body), an order or enquiry link, what the customer gets (table), what they need to supply, how to order, an honest answer on free and do-it-yourself options, what is not included, about 7 FAQs, closing order link, related pages. Place the order link at the top, middle and end.
5. Take service claims (delivery time, price wording, what the order form accepts) only from the live site. Where two live pages disagree, follow one, and list the conflict for the client to confirm. Put a check date beside third-party fees and ask whether the client wants them shown.
6. Fact-check in code against saved source text. Cut a claim that has no source, and report the count as "key facts checked", naming any general guidance that is unsourced.
7. Link only to URLs that return 200. Leave out links to sibling pages or blogs still unpublished, and list those links as a publishing step.
8. Build docx, body HTML and schema from the markdown using a copy of `scripts/build_posts.py` with the Article block replaced by Service + BreadcrumbList (keep FAQPage), and the banner and URL label changed to say it is a service page to build on that exact URL. Parse the JSON-LD and render the docx to check it.
9. Copy finals to `deliverables/service-pages/`. Back up, then update the page's meta and outline cells in every workbook that carries the page plan, and diff all cells.
10. Present: exact URL, title/meta/H1 table with lengths, what the page covers, checks done, client confirmations, publishing steps (sitemap, sibling links), Word file path, next page.

Batch mode ("complete all"):
1. Put all remaining pages in one stage folder. Save the live hub pages and official sources once, and read what each hub actually sells before writing. A planned title or meta may promise something the client does not offer; rewrite it.
2. Write each page as its own text with one shared `check(slug, claims)` function that reports title/meta length, claim matches, link status and banned dashes. Work in groups of 5-7 so one error does not lose the batch.
3. Compare all pages, including earlier ones, by 8-word overlap in code. Rewrite pairs that share a large part of their text, because location variants drift into copies.
4. Write pages that need a client decision too (no keyword in the client's list, overlap with a live page, product fit unclear), but print a HOLD line with the reason at the top of the Word file and save them in `service-pages/on-hold/`. Give each hold a suggested outcome: build, redirect to a named page, or ask.
5. Deliver one `service-pages-publishing-list.xlsx`: a tab in build order (URL, Ready/HOLD, clicks before deletion, title, meta, H1, client question, Word file) and a tab of sibling links to add once both pages are live. Add `Content status` and `Word file` columns to the page plan in every workbook.
6. Reply with the build order, a hold table with suggestions, the checks, what has no source, and the publishing list path. Ask for qualified review of legal deadlines.

When the finished pages and blogs go to a developer, build the package in `seo-pilot-workflow` → `references/handover-and-relocation.md` instead of sending the `deliverables/` folder, which mixes in logs and HTML.

When asked how many pages are left, count from the page plan and the files on disk, split into ready and needs a decision, and compare past clicks of written and remaining pages, so the user can see whether publishing matters more than writing.

## Pitfalls (learned on the team)

- Quantified claims (e.g. "30% faster") must match a source the client gave you; otherwise leave them out or mark "client to confirm".
- Do not propose another page for a term two existing pages already target: fix the cannibalization first.
- Keep competitor material as internal reference only; never reuse their copy or client names.
- The client reads a summary, not a spreadsheet: every finding needs a plain-language "why this matters".
- When the user pauses new blogs, record it in the project CONTEXT and offer only work on existing articles and service pages; rebuilding a deleted service page is not a new blog, so say which it is.
