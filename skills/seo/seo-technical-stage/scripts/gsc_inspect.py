"""Inspect every page that has Search Console impressions with the URL Inspection API, and list submitted sitemaps.

Use when the live site cannot be fetched (bot check) or as a first indexation pass on any site.
Read-only: needs only the webmasters.readonly scope the google_search_analytics connector already holds.

Run with the system Python (the one that can import google_search_analytics_mcp), NOT the browser tool's Python.
If the package is not installed there, set GSA_MCP_DIR to the folder that contains it:
  python gsc_inspect.py --site https://www.example.com/ --start <YYYY-MM-DD> --end <YYYY-MM-DD> --out <stage>/output/ [--account <account_id>]
Outputs: gsc-pages-year.csv, gsc-sitemaps.json, gsc-url-inspection.csv (one row per URL).
"""
import argparse, json, os, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("--site", required=True)
ap.add_argument("--account", default=None, help="connector account_id, e.g. a second Google account")
ap.add_argument("--start", required=True)
ap.add_argument("--end", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--connector", default=os.environ.get("GSA_MCP_DIR"), help="folder that contains google_search_analytics_mcp if it is not importable")
ap.add_argument("--extra", nargs="*", default=[], help="extra URLs to inspect (e.g. http/non-www homepage variants; these 403 on URL-prefix properties)")
a = ap.parse_args()
if a.connector:
    sys.path.insert(0, a.connector)
import pandas as pd
from google_search_analytics_mcp import server as s
from googleapiclient.discovery import build

os.makedirs(a.out, exist_ok=True)
creds = s.load_credentials(a.account)
wm = s._search_console(a.account)
sc = build("searchconsole", "v1", credentials=creds, cache_discovery=False)

rows, start_row = [], 0
while True:
    r = wm.searchanalytics().query(siteUrl=a.site, body={"startDate": a.start, "endDate": a.end, "dimensions": ["page"], "rowLimit": 5000, "startRow": start_row}).execute().get("rows", [])
    rows += r
    if len(r) < 5000:
        break
    start_row += 5000
pg = pd.DataFrame([{"url": x["keys"][0], "clicks": x["clicks"], "impressions": x["impressions"], "position": round(x["position"], 1)} for x in rows]).sort_values("impressions", ascending=False)
pg.to_csv(os.path.join(a.out, "gsc-pages-year.csv"), index=False)
print("pages with impressions:", len(pg))

try:
    sm = wm.sitemaps().list(siteUrl=a.site).execute()
    json.dump(sm, open(os.path.join(a.out, "gsc-sitemaps.json"), "w"), indent=1)
    for x in sm.get("sitemap", []):
        print("SITEMAP", x.get("path"), "downloaded", x.get("lastDownloaded"), "errors", x.get("errors"), "warnings", x.get("warnings"), [(c.get("type"), c.get("submitted")) for c in x.get("contents", [])])
except Exception as e:
    print("sitemaps error:", str(e)[:200])

out = []
for i, u in enumerate(list(pg.url) + a.extra):
    try:
        r = sc.urlInspection().index().inspect(body={"inspectionUrl": u, "siteUrl": a.site, "languageCode": "en"}).execute()["inspectionResult"]
        x, rr = r.get("indexStatusResult", {}), r.get("richResultsResult", {})
        out.append({"url": u, "verdict": x.get("verdict"), "coverage_state": x.get("coverageState"), "robots_txt_state": x.get("robotsTxtState"), "indexing_state": x.get("indexingState"),
                    "page_fetch_state": x.get("pageFetchState"), "last_crawl_time": x.get("lastCrawlTime"), "google_canonical": x.get("googleCanonical"), "user_canonical": x.get("userCanonical"),
                    "canonical_match": (x.get("googleCanonical") == x.get("userCanonical")) if x.get("userCanonical") else None, "sitemaps": "; ".join(x.get("sitemap", [])),
                    "referring_urls": len(x.get("referringUrls", [])), "rich_verdict": rr.get("verdict"), "rich_types": ", ".join(sorted({d.get("richResultType", "") for d in rr.get("detectedItems", [])}))})
    except Exception as e:
        out.append({"url": u, "verdict": "ERROR", "coverage_state": str(e)[:150]})
    time.sleep(0.4)
    if i % 10 == 9:
        print(i + 1, "inspected")
df = pd.DataFrame(out).merge(pg, on="url", how="left")
df.to_csv(os.path.join(a.out, "gsc-url-inspection.csv"), index=False)
print(df.coverage_state.value_counts(dropna=False).to_string())
