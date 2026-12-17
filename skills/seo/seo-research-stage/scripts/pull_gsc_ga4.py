"""Bulk-pull GSC + GA4 to CSV with the google_search_analytics MCP package's own auth.

Run from the TERMINAL tool with the system Python that hosts the connector (the one named in
config.yaml mcp_servers.google_search_analytics.command), NOT from execute_code (its venv has a
broken grpc build and the import fails).

Usage:
  <python312> pull_gsc_ga4.py <site_url> <account_id> <ga4_property_id|-> <out_dir> <cur_start> <cur_end> <prev_start> <prev_end>
Example dates: current = last 3 months ending 2 days before today; prev = same window one year earlier.
GSC data ends ~2 days before today; the MCP tool refuses end dates >= today.
"""
import sys, os, csv, json

# The connector package is normally installed in this Python. If it is not, set GSA_MCP_DIR to the
# folder that CONTAINS the google_search_analytics_mcp package.
if os.environ.get("GSA_MCP_DIR"):
    sys.path.insert(0, os.environ["GSA_MCP_DIR"])
from google_search_analytics_mcp import server as s

site, acc, ga4, out, c0, c1, p0, p1 = sys.argv[1:9]
acc = None if acc in ("-", "default") else acc
os.makedirs(out, exist_ok=True)
svc = s._search_console(acc)


def pull(a, b, dims, name):
    rows, start = [], 0
    while True:  # page past the MCP tool's 1000-row cap
        body = {"startDate": a, "endDate": b, "rowLimit": 5000, "startRow": start}
        if dims:
            body["dimensions"] = dims
        r = svc.searchanalytics().query(siteUrl=site, body=body).execute().get("rows", [])
        rows += r
        if len(r) < 5000:
            break
        start += 5000
    with open(os.path.join(out, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(list(dims) + ["clicks", "impressions", "ctr", "position"])
        for x in rows:
            w.writerow(list(x.get("keys", [])) + [x["clicks"], x["impressions"], round(x["ctr"], 5), round(x["position"], 2)])
    print(name, len(rows))


# site totals: NO dimensions = the only valid headline numbers
for tag, (a, b) in {"cur": (c0, c1), "prev_year": (p0, p1)}.items():
    print("TOTAL", tag, a, b, svc.searchanalytics().query(siteUrl=site, body={"startDate": a, "endDate": b}).execute().get("rows"))

pull(p0, c1, ["date"], "gsc-daily.csv")
for dims, nm in [(["query"], "queries"), (["page"], "pages"), (["query", "page"], "query-page"), (["device"], "device"), (["country"], "country")]:
    pull(c0, c1, dims, f"gsc-{nm}.csv")
for dims, nm in [(["query"], "queries-yoy"), (["page"], "pages-yoy")]:
    pull(p0, p1, dims, f"gsc-{nm}.csv")

if ga4 != "-":
    def ga(name, dims, mets, a, b):
        r = json.loads(s.analytics_report(ga4, a, b, dims, mets, 10000))
        with open(os.path.join(out, name), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(r["dimension_headers"] + r["metric_headers"])
            for x in r["rows"]:
                w.writerow(x["dimensions"] + x["metrics"])
        print(name, len(r["rows"]))
    M = ["sessions", "totalUsers", "engagedSessions", "conversions", "screenPageViews"]
    ga("ga4-channels-cur.csv", ["sessionDefaultChannelGroup"], M, c0, c1)
    ga("ga4-channels-prev.csv", ["sessionDefaultChannelGroup"], M, p0, p1)
    ga("ga4-landing-cur.csv", ["landingPagePlusQueryString", "sessionDefaultChannelGroup"], M, c0, c1)
    ga("ga4-monthly-channels.csv", ["yearMonth", "sessionDefaultChannelGroup"], ["sessions", "engagedSessions", "conversions"], p0, c1)
    ga("ga4-events.csv", ["eventName"], ["eventCount", "conversions"], c0, c1)
