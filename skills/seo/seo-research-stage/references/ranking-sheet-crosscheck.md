# Ranking-sheet ingestion and GSC cross-check

Use for the `ranking-report` stage when the user supplies a rank-tracker export (often one tab per tracked location, plus a "last N months" copy tab).

## Parse

1. Walk the sheet rows: a `Location: <name>` row starts a block; the next row with a blank first cell holds the date headers; rows until `Average...` are keyword rows. Strip suffixes like `(Started dd.mm.yy)` from the location name. Normalise every header date to ISO (mixed `dd-mm-yyyy`, `dd/mm/yyyy`, `dd-mm-yy` and real datetimes occur in one row).
2. Treat `NA` as "not in the tracker's depth", not as a number. Save a long CSV (location, keyword, date, position) and a wide CSV.
3. `pivot_table` drops keyword rows that are NA on every date, so a location silently shrinks (22 phrases become 14). Count phrases from the long file, and report how many were never ranked.
4. Check whether the "last N months" tab is a copy of the main tab (compare the overlapping columns row by row). If identical, say it adds no data.
5. The sheet's `Average Search Position` rows ignore NA, so the average improves when weak phrases drop out or new ones enter. Report phrases ranked, top 1/3/10, outside 10 and NA separately, and compare like-for-like phrase sets.

## Cross-check against GSC (mandatory)

1. Pull query rows for the whole sheet period (and the latest full month) with the paginated script (`scripts/pull_gsc_ga4.py` pattern, dimension `query`). Match sheet phrases to GSC queries on lowercase-trimmed text.
2. Per location tab: phrases with any GSC impressions, total impressions and clicks. Location-modified phrases ("turf rolls near <town>") are often tracked at #1 while real searchers use short forms ("turf <town>", "<product> near me"): when a tab's phrases have near-zero impressions, say its average is a vanity metric.
3. Coverage: tracked-phrase impressions / total query-row impressions. List the top untracked non-brand queries by impressions and clicks; they are the next tracking list.
4. Compare the tracker's last-check position with the GSC average position for the latest month, phrase by phrase. A tracker is one location on one day; GSC is the average over real searches. Quote GSC for Google positions and label the sheet as a snapshot. Also flag phrases the tracker shows as NA but GSC shows with impressions.
5. A step change in the tracker average (e.g. one month) is not a cause: record it as unverified and ask the client what changed.
