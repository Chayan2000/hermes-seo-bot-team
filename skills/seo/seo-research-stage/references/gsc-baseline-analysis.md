# GSC baseline: bulk pull and analysis recipe

## Why script the pull
The `search_console_query` MCP tool returns at most 1,000 rows, ordered by clicks, with zero-click rows in alphabetical order, and every row lands in the chat context. You cannot find the high-impression, zero-click queries (the real opportunities) from it, and a daily series for a year costs ~25k tokens. Use `scripts/pull_gsc_ga4.py` (runs the connector's own auth, pages with `startRow`, writes CSVs) and only use the MCP tool for tiny checks (site list, no-dimension totals).

- Run it with the terminal tool and the system Python named in `config.yaml` (`mcp_servers.google_search_analytics.command`). From `execute_code` the import fails (grpc build in Hermes' venv).
- If it fails, fall back to MCP calls with small `row_limit`s and say the query rows are truncated; never paste whole daily/query dumps into the chat.

## Several Google accounts
The connector holds one login per `account_id`. If the site is not in `search_console_sites` for the default account, and the user names another account or says one was connected, list the sites again with that `account_id` before declaring a blocker. The same site's GA4 property can sit under a different account than its GSC property: check `analytics_properties` for each.

## Analysis checklist (pandas on the saved CSVs)
1. Totals: no-dimension query for current window, same window a year earlier, and last 30 days vs the prior 30 days vs the 30 days before that (a recent drop hides inside a healthy 3-month total).
2. Monthly clicks/impressions: group the `date` rows by month (daily rows are site totals, so summing them is valid; summing query or page rows is not). Compare the same calendar days YoY for a partial month.
3. Position bands on query rows (0-3, 3-10, 10-20, 20-50, 50+): impressions and clicks per band. A large share of impressions at 10-20 is the main "page 2" opportunity.
4. Brand vs non-brand by regex on the brand name; report as share of the clicks visible in query rows, and state how much of the site total those rows cover.
5. Topic groups by keyword regex (product lines) with impressions, clicks, average position.
6. Opportunity files: pos<=10 with impressions>=50 (CTR gap), pos 10-20 with impressions>=100 (quick wins).
7. YoY and 30-day change tables for pages and queries (outer merge, fill 0) to find losers.
8. Cannibalisation: query x page rows, queries with 2+ URLs and meaningful impressions. Report which URLs appear, not their positions as the site's position.
9. Out-of-area or off-topic pages with impressions and few clicks (location pages for areas the client may not serve): ask the client to confirm service areas before recommending removal.
10. GA4 by channel (sessions, conversions, YoY), key events, and `(not set)` landing pages.

Save derived tables to `output\` and cite them as evidence.
