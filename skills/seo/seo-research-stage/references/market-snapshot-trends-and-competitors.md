# Market snapshot for keyword research: Google Trends + local competitors

## Google Trends
- Pull with `scripts/trends_pull.py` (terminal, system Python, `--geo <country code>`). The Trends web page in the automation browser usually returns HTTP 429; do not loop on it. On a 429 from the script too, stop and say Trends was unavailable.
- Trends is RELATIVE (0-100 per request). Never quote a level across separate pulls. Use (a) single-term 5-year pulls for seasonality and change, (b) one same-scale comparison pull (max 5 terms) for category size, (c) related queries for rising intent.
- Low-volume terms are noisy (many zero weeks): lean on the broader term for shape and flag the noise.
- Metrics worth computing from the weekly CSV: monthly index averaged over full prior years; share of annual interest in the peak months; current window (e.g. last 6 weeks) vs the same weeks last year and the year before; last 12 months vs the previous 12. Use these to separate seasonality from a real ranking loss: if the market is flat YoY but site clicks fell, the cause is not demand.
- Seasonal products can peak opposite to the core product (e.g. patio heaters vs garden chairs): flag the one that peaks now.
- Sub-national (county/city) splits are usually unavailable (town-level zeros): say so rather than implying a local view.
- Label: `Google Trends <geo>, <date>, relative interest, not search volume`.

## Local competitor discovery and page comparison
1. `web_search` the 4-6 core money queries (Bing/DDG results: label as such, not Google). Take the recurring local domains; skip directories unless they dominate.
2. Fetch each competitor page with `requests` (title, meta, H1, word count, price shown, delivery info, FAQ, reviews, schema @types) and save one CSV row per page.
3. Validate every row: a title like "One moment, please..." or a ~10-word body is a bot-check page, not content. Drop it from counts and report it as blocked; do not average it in.
4. Report counts out of the pages that actually loaded ("price shown on 3 of 7"), plus median length.

## Keyword map from GSC when volumes are missing
Without Keyword Planner, use GSC impressions/clicks/position over the longest window as the demand column and label it. Build the map in one script: keyword list by cluster with intent, target URL, page-exists flag, current ranking URL and number of URLs showing (GSC query x page), cannibalisation risk (1 URL low, 2-4 medium, 5+ high), action. Only mark `new page` when no URL shows for the intent; otherwise `new page: unconfirmed`. Sum impressions per cluster to rank where effort goes.
