---
name: seo-research-stage
description: "Research stages: GSC/GA4 baseline, keyword research, intent, competitor gap, ranking reports."
author: Chayan Sarkar
license: MIT
---

# SEO Research Stage

The method the team's seo-researcher used, written for one agent working in stage folders (`seo-pilot-workflow`). Save everything to the stage's `output\` folder and cite it by absolute path.

## Data sources and how to label them

| Source | Use for | Label in every table and finding |
|---|---|---|
| GSC (google_search_analytics MCP) | Real clicks, impressions, CTR, position per query and page | `GSC Search Analytics API, <start>-<end>, <filters>` |
| GA4 (same MCP) | Organic sessions, engagement, conversions per landing page | `GA4 Data API, <start>-<end>` |
| Keyword Planner (Google Ads API or a CSV the user exports) | Search volume, competition, bid ranges | `Google Ads Keyword Planner, <location>, <date>` |
| `web_search` | Who ranks, SERP features, competitor discovery | `Bing API via web_search, <locale>, <date>: not Google rankings` |
| Live Google check (geo-rank-tracker, user's Chrome) | Confirmed Google positions for a location | `Live Google, gl=<cc>, <location>, <date>, <N> results checked` |
| User ranking reports | Historic positions | `<file path> (tool, export date)` |

- No source, no number. If volume data is unavailable, write "volume: not available" rather than estimating.
- Never put Bing and Google positions in the same column. If you have both, add a short table comparing them.
- Report search depth precisely: "not found in 48 results returned", not "not in top 50".
- An authenticated tool in the automation browser is not the user's logged-in Chrome: for Keyword Planner, GSC or GA4 data you cannot reach, ask the user for a CSV export.

## gsc-baseline

1. Confirm which GSC property and GA4 property belong to the site: call `search_console_sites` first. Only if the site is not listed, return `blocked` with the exact access needed.
2. Pull, for the last 3 months, and the same period a year earlier when the user asks for trend:
   - site totals: one query with no dimensions. These are the headline numbers; never sum page or query rows (anonymised queries are missing from rows).
   - queries: clicks, impressions, CTR, position (top 1,000 by impressions). This is the site's position for a query.
   - pages: clicks, impressions, CTR, position
   - query × page pairs for the top pages (needed for cannibalization and mapping). They show which URL ranks; never quote a query × page position as the site's ranking for the query.
3. Save each pull as CSV in `output\` (`gsc-queries.csv`, `gsc-pages.csv`, `gsc-query-page.csv`), with the date range in the report.
4. Find and report:
   - High impressions, low CTR on position 1-10 (title/meta opportunity): list query, page, position, CTR.
   - Queries on position 8-20 with real impressions (quick-win content opportunities).
   - Pages that lost clicks versus the comparison period (refresh candidates), with the numbers.
   - Cannibalization: two or more of the site's URLs getting impressions for the same query.
   - Branded vs non-branded split.
5. GA4: is it linked and recording organic traffic? If not, that is a finding (P5 foundation), not a reason to stop.

## keyword-research

1. Seeds: from the brief, the site's service/product pages, and GSC queries (if a baseline exists, read `gsc-queries.csv`).
2. Expand with Keyword Planner (location set explicitly to the target market) or user exports. Record the location used.
3. Classify each keyword: intent (informational / commercial / transactional / navigational / local), funnel stage, and whether a SERP feature dominates (local pack, AI Overview, shopping, video).
4. Competitor gap: find 3-5 real organic competitors from `web_search` / live checks for the core terms (not directories, unless directories dominate; then say so). List keywords they cover with a page that the site has no page for.
5. Build the **query-to-URL map** (mandatory), saved as `keyword-map.csv`:
   `keyword | volume (source) | intent | target URL | page exists? | current ranking URL (source) | cannibalization risk | action (keep / optimise / new page / consolidate)`
6. **Do not recommend a new page until GSC query × page data shows no existing URL already serves the intent.** If GSC is unavailable, mark the recommendation "new page: unconfirmed, check GSC first".
7. Group keywords into clusters with one primary keyword per URL.

## competitor-gap (when run as its own stage)

Same as keyword-research steps 4-6, plus per competitor: the page that ranks, its format (guide, service page, tool, list), visible trust signals (reviews, case studies, pricing, credentials). Competitor screenshots and copy are internal references only: never recommend copying them.

## ranking-report ingestion

1. Read the user's file; note tool, export date, location, device.
2. Normalise dates to ISO `YYYY-MM-DD`; flag any column dated in the future as a data error, not history.
3. Cross-check a sample against GSC positions; flag contradictions instead of choosing one silently.
4. Output a clean CSV plus findings on movers, losses and gaps.

## Pitfalls (learned on the team)

- A technical issue is not proof of a ranking loss. Keep the causal link "unverified" unless the data shows it.
- One snapshot is not a baseline: positions vary by location, device and VPN exit. Label single checks as snapshots.
- AI Overview presence and AI Overview citation are separate columns.
- Verify an odd title or H1 in raw HTML (`view-source:` or a fetch) before reporting it; browser tab markers are not page content.
- Google "unusual traffic" or repeated CAPTCHA: stop live checks, say so, fall back to GSC. Do not retry in a loop.
- Never present placeholder metrics ("42% lift", "Fashion Retailer") as client evidence.

## Hand-off to the next stage

Your `report.json` findings and the CSVs are the only things the next stage sees. Name columns clearly, keep one row per keyword or page, and list every output file in `artifacts`.
