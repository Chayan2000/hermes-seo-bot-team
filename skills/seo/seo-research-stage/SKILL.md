---
name: seo-research-stage
description: "Research stages: GSC/GA4 baseline, keyword research, intent, competitor gap, ranking reports."
author: Chayan Sarkar
license: MIT
---

# SEO Research Stage

The method the team's seo-researcher used, written for one agent working in stage folders (`seo-pilot-workflow`). Save everything to the stage's `output/` folder and cite it by absolute path.

## Data sources and how to label them

| Source | Use for | Label in every table and finding |
|---|---|---|
| GSC (google_search_analytics MCP) | Real clicks, impressions, CTR, position per query and page | `GSC Search Analytics API, <start>-<end>, <filters>` |
| GA4 (same MCP) | Organic sessions, engagement, conversions per landing page | `GA4 Data API, <start>-<end>` |
| Keyword Planner (Google Ads API or a CSV the user exports) | Search volume, competition, bid ranges | `Google Ads Keyword Planner, <location>, <date>` |
| `web_search` | Who ranks, SERP features, competitor discovery | `Bing API via web_search, <locale>, <date>: not Google rankings` |
| Live Google check (a rank-tracking skill if one is installed, otherwise the browser tool or a check the user runs) | Confirmed Google positions for a location | `Live Google, gl=<cc>, <location>, <date>, <N> results checked` |
| User ranking reports | Historic positions | `<file path> (tool, export date)` |

- No source, no number. If volume data is unavailable, write "volume: not available" rather than estimating.
- Never put Bing and Google positions in the same column. If you have both, add a short table comparing them.
- Report search depth precisely: "not found in 48 results returned", not "not in top 50".
- An authenticated tool in the automation browser is not the user's logged-in Chrome: for Keyword Planner, GSC or GA4 data you cannot reach, ask the user for a CSV export.

## gsc-baseline

1. Confirm which GSC property and GA4 property belong to the site: call `search_console_sites` first. If the site is not listed, still try one `search_console_query` per property form (`https://www.<d>/`, `https://<d>/`, `sc-domain:<d>`); a generic "request failed" on all three means the connected Google account has no access. The connector lists only the accounts it holds (check `list_google_accounts`), so a user-named email may not be the connected one; when the user says a second account was connected, re-run `search_console_sites` with that `account_id` before calling it a blocker (see `references/gsc-baseline-analysis.md`). Check GA4 separately with `analytics_properties` (match by account/display name): GA4 access does not imply GSC access. The automation browser is not signed in to Google and the vault may be empty, so do not attempt a Google login; if the user says GSC is open in their own Chrome (or names a Chrome profile), read it from that session instead (`references/user-chrome-gsc-semrush.md`); otherwise return `partial`/`blocked` for the GSC part, use GA4 organic landing pages + the ranking sheet as the baseline, and tell the user the exact fix (grant/verify the property for the connected account, or export Performance > Queries and Pages as CSV for the last 16 months).
2. Pull with `scripts/pull_gsc_ga4.py` (terminal tool, system Python; saves full CSVs, pages past the 1,000-row MCP cap, keeps data out of the chat) rather than many `search_console_query` calls; recipe and analysis checklist in `references/gsc-baseline-analysis.md`. Always include last 30 days vs prior 30 days, not just the 3-month window. Pull, for the last 3 months, and the same period a year earlier when the user asks for trend:
   - site totals: one query with no dimensions. These are the headline numbers; never sum page or query rows (anonymised queries are missing from rows).
   - queries: clicks, impressions, CTR, position (top 1,000 by impressions). This is the site's position for a query.
   - pages: clicks, impressions, CTR, position
   - query × page pairs for the top pages (needed for cannibalization and mapping). They show which URL ranks; never quote a query × page position as the site's ranking for the query.
3. Save each pull as CSV in `output/` (`gsc-queries.csv`, `gsc-pages.csv`, `gsc-query-page.csv`), with the date range in the report.
4. Find and report:
   - High impressions, low CTR on position 1-10 (title/meta opportunity): list query, page, position, CTR.
   - Queries on position 8-20 with real impressions (quick-win content opportunities).
   - Pages that lost clicks versus the comparison period (refresh candidates), with the numbers.
   - Cannibalization: two or more of the site's URLs getting impressions for the same query.
   - Branded vs non-branded split.
5. GA4: is it linked and recording organic traffic? If not, that is a finding (P5 foundation), not a reason to stop. If `analytics_properties` does not list the site, read GA4 from the user's signed-in Chrome (`references/user-chrome-gsc-semrush.md` -> GA4) before saying it is missing.
6. Site with deleted/relaunched pages (or a broken-links sheet): HTTP-check EVERY URL in the GSC pages report (status per row into `gsc-pages.csv`) and report the share of clicks/impressions sitting on 404 URLs; map each sheet URL to its GSC clicks/impressions/position (`broken-links-traffic-map.csv`). URLs that already rank are rebuilt on the same URL first because Google already has the position. Build a weekly/daily click series to date the drop, but keep the cause "unverified" until the user confirms the deletion date. Region or city demand counted from query rows is an indicator only (top-1,000 cap), label it so.
7. **Always read the Page indexing report** (Indexing > Pages), not just Performance: the user expects the baseline to cover "the issues", and a 404 check on performance URLs misses indexed/not-indexed state. Open each "Why pages aren't indexed" reason, save the URLs to `gsc-page-indexing-raw.json`, then bucket them: build files (`/_next/`, favicons: ignore), pages that should rank but are crawled/discovered-not-indexed (HTTP-check status, robots meta, canonical, word count, and whether the sitemap lists a redirecting URL, e.g. trailing-slash variants that 308), deleted pages (feed the rebuild list), duplicate/canonical items, and expected exclusions (search-result, checkout). Say the cause is unconfirmed when Google gives no reason. Recipe: `references/user-chrome-gsc-semrush.md` -> Page indexing. The Experience, Security & Manual Actions and Links reports are covered in `seo-technical-stage` step 5b; when the user asks "did you check the issues", cover both.

## keyword-research

1. Seeds: from the brief, the site's service/product pages, and GSC queries (if a baseline exists, read `gsc-queries.csv`).
2. Expand with Keyword Planner (location set explicitly to the target market) or user exports. Record the location used. Pull volumes with `scripts/keyword_planner_pull.py`; reading rules (merged variants, country-wide near-me volumes, unreliable CPC, paid-only competition) are in `references/keyword-planner-volumes.md`. If Keyword Planner is connected after the stage was run without volumes, re-run the stage in place, re-gate, and revise any earlier priority the volumes contradict.
3. Classify each keyword: intent (informational / commercial / transactional / navigational / local), funnel stage, and whether a SERP feature dominates (local pack, AI Overview, shopping, video).
4. Competitor gap: find 3-5 real organic competitors from `web_search` / live checks for the core terms (not directories, unless directories dominate; then say so). List keywords they cover with a page that the site has no page for. For a local business also take a market snapshot (Google Trends seasonality, YoY, rising related queries) and a competitor page comparison: recipe, script `scripts/trends_pull.py` and pitfalls in `references/market-snapshot-trends-and-competitors.md`.
5. Build the **query-to-URL map** (mandatory), saved as `keyword-map.csv`:
   `keyword | volume (source) | intent | target URL | page exists? | current ranking URL (source) | cannibalization risk | action (keep / optimise / new page / consolidate)`
6. **Do not recommend a new page until GSC query × page data shows no existing URL already serves the intent.** If GSC is unavailable, mark the recommendation "new page: unconfirmed, check GSC first".
7. Group keywords into clusters with one primary keyword per URL.
8. When the user says "high volume focus but include all volume types": list every tier (high / mid / low / long-tail, tagged in a `volume_tier` column) and sort and prioritise by volume; never drop low-volume rows, never let them lead. Pull Semrush (user's Chrome tab) and Keyword Planner into separate volume columns. Define the tier cut-offs for the niche in the report (e.g. High 500+, Mid 100-499, Low 10-99, Long-tail <10 or GSC-only) and build the high-volume shortlist only from non-navigational terms; official-portal searches and second-language demand are handled per `references/keyword-planner-volumes.md`.
9. Map every keyword to a target URL against the site's real inventory: read `sitemap.xml` and HTTP-check the target URLs first, so `page exists?` and the action (optimise / recreate a URL that ranked in GSC and now 404s / new page / new article) are facts, not guesses. Put a `priority` column (P1 = high-volume, non-navigational, in the focus markets) and build the Excel with sheets: shortlist, all keywords, official-portal terms, one per focus market, backlog markets, competitor keywords.

## competitor-gap (when run as its own stage)

Same as keyword-research steps 4-6, plus per competitor: the page that ranks, its format (guide, service page, tool, list), visible trust signals (reviews, case studies, pricing, credentials). Competitor screenshots and copy are internal references only: never recommend copying them.

## ranking-report ingestion

1. Read the user's file; note tool, export date, location, device.
2. Normalise dates to ISO `YYYY-MM-DD` (sheets often mix text formats such as `27-02-2026` and `30/10/2026` in one header row, and may have a datetime in the first column). Run `date` in the terminal to get today's date; flag only columns dated after today as a data error, not history.
3. Cross-check EVERY tracked phrase against GSC impressions, not a sample; flag contradictions instead of choosing one silently. Method, pitfalls (NA handling, dropped all-NA rows, duplicate tabs) and the coverage calculation are in `references/ranking-sheet-crosscheck.md`.
4. Output a clean CSV plus findings on movers, losses, gaps, and tracked-vs-untracked demand.

## Pitfalls (learned on the team)

- A technical issue is not proof of a ranking loss. Keep the causal link "unverified" unless the data shows it.
- One snapshot is not a baseline: positions vary by location, device and VPN exit. Label single checks as snapshots.
- AI Overview presence and AI Overview citation are separate columns.
- Verify an odd title or H1 in raw HTML (`view-source:` or a fetch) before reporting it; browser tab markers are not page content.
- Google "unusual traffic" or repeated CAPTCHA: stop live checks, say so, fall back to GSC. Do not retry in a loop.
- The MCP `search_console_query` tool sorts by clicks and cuts at 1,000 rows, so it hides high-impression zero-click queries. Never judge opportunity from a truncated pull.
- A healthy 3-month total can hide a recent collapse: compare the last 30 days with the prior 30 and with the same days a year earlier before calling the trend good or bad, and separate seasonality from position loss.
- Never present placeholder metrics ("42% lift", "Fashion Retailer") as client evidence.

## Hand-off to the next stage

Your `report.json` findings and the CSVs are the only things the next stage sees. Name columns clearly, keep one row per keyword or page, and list every output file in `artifacts`.
- Google Trends in the browser returns 429 from automation IPs; use `scripts/trends_pull.py` instead and treat all Trends numbers as relative, never as volume.
- A competitor or client page whose title is "One moment, please..." (HTTP 200) is a host bot-check, not content: exclude it from comparisons and record it as blocked.
- Build `report.json`/`report.md` from a script that reads the saved CSVs, but type-check every count written in prose ("40 queries", "5 of 12 phrases") against the data before gating: hard-coded numbers drift when the data is re-cut, and the gate does not catch them.
- Never make the user approve the same thing repeatedly (Chrome debug prompts, folder questions): batch the work over one persistent connection and ask each question once.
