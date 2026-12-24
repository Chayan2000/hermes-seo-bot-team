# Keyword Planner volumes: pull, read, caveats

Use after the keyword map exists (or to build it). Label every figure `Keyword Planner, <country>, <months covered>, <pull date>`; GSC impressions stay in their own column.

## Pull

- Run `scripts/keyword_planner_pull.py <keyword-map.csv> <output dir> <country code> [--ideas seed1,seed2,...]` from the terminal with the system Python. It needs a Keyword Planner MCP server that offers `get_historical_metrics` and `get_keyword_ideas` (this repo does not install one): put its start command in `KEYWORD_PLANNER_MCP`, with its Google Ads credentials in the environment. Without one, ask the user for a Keyword Planner export. It saves raw JSON + a CSV with the 12 monthly values; do not paste MCP results into the chat or hand-transcribe them.
- Run pandas/analysis scripts from the terminal tool too: a subprocess started from `execute_code` uses the agent's own Python, where numpy/pandas can fail to import.
- `get_historical_metrics`: max 20 keywords per call (the script batches). `get_keyword_ideas`: max 5-ish seeds per call is enough; ideas are national head terms, so filter out retailer brand variants before adding anything to the map.

- For many seed groups (one per region/city/topic) write a small stdin/stdout JSON-RPC script like `keyword_planner_pull.py` that calls `get_keyword_ideas` per group with `limit` 500 and saves raw JSON; run it from the terminal tool. Ideas carry only `avg_monthly_searches` (no monthly series). Terms found only in Semrush or GSC that you want a Keyword Planner volume for go through `get_historical_metrics` (20 per call); a batch that returns non-JSON text is a transient error, so catch it and re-run.
- **Multilingual markets**: add the `language_id` for the second language (e.g. `1002` for French) with seeds in that language; English seeds show tiny volumes for a market that searches in another language. Label those rows `Keyword Planner, <country> (<language>)`.

## Official-portal and mixed-intent terms

When the niche has an official government site (licences, permits, public records), the biggest volumes are brand/navigational searches for that portal. Tag each keyword `Navigational (official portal)`, `Mixed` or `search/how-to intent`, add a `realism` column, keep navigational rows on their own sheet as supporting terms, and build the high-volume shortlist only from non-navigational rows. Also drop off-topic neighbours that match the niche words with a noise regex, then eyeball the top 100 by volume before delivering.

## Read it correctly

- **Rows missing**: Google merges close variants, so some keywords return no row. Say "no separate row (grouped with a close variant)"; do not write 0.
- **Identical series = one keyword**: if two keywords return the same 12 monthly values (e.g. a typo/plural variant), count the volume once in cluster totals and note which row carries it. Detect it in code by comparing the 12-value tuples.
- **"near me" volumes are country-wide**, not local. Compare with GSC impressions per month (impressions / months in range) to show the reachable share; the local-city terms are usually tiny, which is a finding, not a data error.
- **Competition / competition_index is paid-ad competition**, not organic difficulty. Use only as a rough cost-to-win signal and say so.
- **CPC fields**: the tool labels them USD, but values can be implausibly large (far above what a click on a low-value product could cost), probably the Ads account currency or scaling. Save them "as returned", do not use them in findings, and ask the user to confirm the Ads account currency.
- **Seasonality**: the 12 monthly values give the seasonal ratio directly (e.g. peak-quarter average vs the current month); cross-check with Trends.
- Monthly data covers the 12 months ending last month; state the range.

## Fold into the map

- Replace the `volume` placeholder with `kp_avg_monthly_searches`, add peak-quarter and current-month columns, competition index, and a note column for missing/grouped rows.
- Terms added from ideas have no monthly series: keep them in the map but exclude them from cluster totals (flag column), so totals compare like with like.
- Re-rank clusters by volume: a cluster that looked big on GSC impressions can be small on volume; revise earlier priorities explicitly instead of leaving both views.
