# Blog post writing: recipe and pitfalls

Use with the `content-writing` section of SKILL.md. Stage folders: `01_content-audit`, `02_content-brief`, `03_content-writing`, `04_pre-publish-check`.

## 01 Site style audit
1. Download `sitemap.xml` and the `/articles` index page. Merge the two sets of article links (either can miss some), and skip copies in other languages unless the user asks for them.
2. For each article, parse with an HTMLParser script and save `articles-live.json` (ordered blocks of tag and text, headings, internal and external links, JSON-LD) plus `articles-structure.csv`. The CSV has one row per article: title/meta lengths, H2/H3 counts, words, average sentence and paragraph words, you/we counts, schema types, byline date.
3. Join with GSC page clicks from the earlier baseline, and state which format earns the clicks (e.g. how-to articles).
4. Also read one newer service page. It is often more concrete than the old articles and is the better model for specific facts.
5. Check the status of every in-body link (exclude nav, footer and menus). Broken service-page CTAs across all articles are a High finding.
6. Write `style-guide.md`: what worked (table), page template in order, voice, rules for new posts.

## 02 Brief and research
- Volumes: Keyword Planner for the client's country, from a connector if one is installed (e.g. `get_historical_metrics`, 20 per call) or an export from the user. Save a compact CSV labelled "Keyword Planner, <country>, <date>"; terms with no row are written "no Keyword Planner row".
- GSC: regex-filter the saved query export per topic into `gsc-topic-queries.json`. Quote impressions and position, never summed totals.
- SERP: reuse the earlier live Google check file (date-labelled) and read competitor headings only, to find gaps. Never copy their text.
- Sources:
  - Find official URLs with `web_search`, labelled Bing/DDG and not Google.
  - Fetch with a urllib script that saves text per URL.
  - Name files `<slug[:80]>_<md5[:6]>.txt`, because long URLs sharing a prefix overwrite each other when truncated.
  - Fall back to an unverified SSL context for public pages with certificate-chain errors.
  - Download PDFs and extract them with `pymupdf`.
  - Pages that refuse scripted fetches (some government sites) usually load in a `browser_exec` session; save `document.querySelector('main').innerText`. Check the saved character count, not just HTTP 200: some sites return 200 with an empty JavaScript shell, and need the browser plus a wait of about 8 seconds.
  - When an official help page is down, look for the same rule in that body's published manual or in the law itself.
  - A site returning 503 to both routes: name it without feature claims and recheck it in pre-publish-check.
- Prefer current official pages over old documents. An old fee notice is not today's fee; use the live pricing page.
- Brief per post: URL slug, keyword and volumes, GSC evidence, intent, who ranks, gap, overlap risk with existing articles (and the fix: distinct angle plus two-way links), title/meta/H1, outline with source IDs per section, FAQ list, live internal links with anchors, outbound official links, schema, word range from the ranking pages and the site's best posts, E-E-A-T notes.
- Save the titles and metas in `title-meta.xlsx` (Slot, URL, Primary Keyword, Suggested Title/Meta plus lengths, H1), and run the `meta` gate.

## 03 Writing
1. Re-read each brief and `style-guide.md`. Write one `output/posts/<slug>.md` per post with front matter (title, meta_description, summary_line, slug, primary_keyword, author, hero_image_alt), then the body in the site template: H1, summary line (= meta), short intro, question H2s, a "<primary keyword>: Step by Step" H2 with numbered H3 steps, one or two tables, `## Frequently Asked Questions (FAQs)` with `**1. Question?**` + answer on the next line, closing CTA H2 that repeats the service phrases.
2. Link official sources inline at the claim (YMYL facts need them even when the site's older posts have none); CTAs go only to live service pages.
3. While writing, check every specific sentence against its saved source text (grep the `sources/` file), not your memory. Soften or cut wording the source does not support: superlatives ("most common mistake"), product details ("free account"), and examples that add detail the source lacks. Copy brackets and thresholds with the source's exact boundaries ("over 10,000, up to and including 50,000").
4. Scan in code: body word count per post, zero em/en dashes, no non-house spelling (e.g. `neighbour|favour|centre|metre|licence` for a US-spelling site).
5. Build the paste-ready files with `scripts/build_posts.py <posts_dir> <out_dir> <site_root> "<Org name>" --lang <e.g. en-GB>`: per post a `.docx` (CMS field table with lengths, body with live hyperlinks, schema appendix), `-body.html` and `-schema.html` (Article + FAQPage parsed from the FAQ section). Then `json.loads` every JSON-LD block, render one docx with `soffice --headless --convert-to pdf` and look at a page: no raw `**` or `|` should show.
6. report.json lists every post file as an artifact; open items for pre-publish-check (a source that was down, a claim about the client's other pages) go in as Low findings.

## 04 Pre-publish check (fact-check + launch readiness)
1. Copy the stage 03 `.md` posts to `04_pre-publish-check/output/posts-final/` and edit only there. Stage 03 drafts stay as they were, and the user is told to use the final folder or `deliverables/`.
2. Claim-level fact check in code: list every specific claim per post as (post, claim, source URL, [exact quotes]). Load the saved source text (sources index, the site's live-page JSON, or a fresh browser recheck JSON), whitespace-normalise it, and assert every quote is a substring. A miss usually means the quote is paraphrased, so fix the quote, not the verdict. Verdicts are `Verified`, `Verified (wording corrected)`, `REMOVED: <why>` or `SOFTENED: <why>`. Any sentence with no saved source is removed or softened, never kept on trust.
3. Recheck the open items in a `browser_exec` session and save the page text to `browser-recheck-<date>.json`: sources that were down, pages the script timed out on, and claims about the client's own order pages (e.g. "accepts an address"). If a site is still down, remove the mention.
4. Link check script over the final posts. Every in-body link must be 200. Each planned slug must still be 404, so nothing is overwritten. A timeout is not a fail if the page loads in the browser; note that in the log.
5. Style/schema QA in code: title/meta lengths and keyword lead, one H1, dashes, house spelling, own-service prices, average sentence vs the style guide. Also check the FAQ count in the JSON-LD against the `**n.` questions on the page. Rebuild the files with `scripts/build_posts.py` and run the `meta` gate on a final title/meta sheet.
6. Deliverables: `fact-check-log.xlsx` (sheets: Fact-check log, Link check, Style and schema), `final-title-meta.xlsx` and `pre-publish-checklist.md`. The checklist covers the summary field, hero alt, byline, canonical/sitemap after publish, post-publish cross-links and request indexing. Copy them with the final posts into `deliverables/`. Report the counts (verified / removed / softened) and each changed sentence.

## Fact-check articles that are already live

Use for older posts someone else wrote. Report first; change the live text only after the user approves.
1. Print the full text of every article and list each testable claim: fees, times, coverage, names of official bodies and systems, who is eligible, what a product or document includes, legal and tax statements. General advice needs no source.
2. Compare the articles with each other, the order pages and the homepage before looking outside. Contradictions inside the site (delivery time, areas covered, what the product includes) are the quickest errors to prove.
3. Reuse the project's saved sources and `sources.csv`, then find official pages for the rest. Save each page's text and check its length, because blocked pages return almost nothing; load those in the browser.
4. Look for four faults: wrong, too absolute for every region, out of date (system names), and unsafe advice. Also note a free official source the article leaves out.
5. Write the exact replacement for each fault. Where no source supports a number or time, remove it instead of finding a new guess. Fix the same claim everywhere it appears, including the FAQ.
6. Assert in code: the current text is on the live page, each evidence quote is in the saved source, new links open, no dashes, and note any bold or link the replacement would drop. Build the new bodies now, so approval leads straight to publishing.
7. Read each replacement against its evidence once more. A quote that only shares a word with the claim passes the code check but proves nothing.
8. Deliver one workbook, with the same tabs in every action plan: corrections (priority, blog, current text, replacement, links, why, official source, status), confirmed claims with source wording, and claims not confirmed with who can confirm them.
9. Reply with counts by priority, a short table of the high ones, what held up, and that this is not a legal review. Then ask for one "go". To publish, use `seo-pilot-workflow` -> `references/contentful-check.md` ("Small fixes inside existing text") or the WordPress reference.

## Pitfalls
- Run `build_posts.py` (python-docx) with the system Python: from the terminal, or from the agent's own Python session via `subprocess` with `PYTHONPATH` and `PYTHONHOME` removed from `env`. Importing it in the kernel itself can fail because the venv shadows `lxml`.
- Build planned URLs from the site root plus the post's front-matter `slug`, then regex-check every sheet for a domain followed directly by a letter: joining the domain and a bare slug drops the blog folder (e.g. `/articles/`) and gives the client dead links.
- Scope a rule to the places the source covers ("In <region A> and <region B>, ..."), not the whole country: rules can differ by region.
- When two official figures seem to conflict, read the full sentence on both pages before calling it a conflict: one may exclude a category the other includes.
- Copy finals to `deliverables/` one file at a time with error handling: a Word file the user has open is locked and stops the whole script. Report any file that was not refreshed.
- Read monthly Keyword Planner values as well as the average: a recent spike can hide behind a low average. Report it as recent, not as a stable volume.
- Table cells are claims too ("free account", "paid account"). Fact-check them against the source wording like sentences.
- Do not reuse a GSC/Keyword Planner number from the plan sheet in the brief without re-pulling it. Say when it changed.
- Planned link targets in the calendar may 404. Never put an unbuilt URL in a post.
- Match the site's spelling convention (US, British or other), counted across the articles, rather than assuming the market's.
- Keep made-up examples of records and reference numbers labelled "for illustration, not a real record".
