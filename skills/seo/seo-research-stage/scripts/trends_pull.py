"""Google Trends pull for market snapshots, without the Trends web page.

Why: the Trends web page often returns HTTP 429 to automation/VPN IPs, while the JSON endpoints it calls
answer a plain `requests` session that first picks up a cookie from trends.google.com.
Run from the terminal with the system Python (needs `requests`). Values are RELATIVE interest (0-100
per request), not search volume.

Usage:  python trends_pull.py <out_dir> --geo GB "garden chairs" "garden tables"      (each term pulled alone, 5 years)
        python trends_pull.py <out_dir> --geo GB --compare "garden chairs,garden tables"   (same-scale comparison, max 5 terms)
        python trends_pull.py <out_dir> --geo GB --related "garden chairs"          (top/rising related queries, 12 months)
--geo is a country code (GB, US, IN, ...) or a region such as US-CA; leave it out for worldwide.
"""
import csv, datetime as dt, json, os, sys, time
import requests

UA = "Mozilla/5.0 (compatible; SEO-audit)"
S = requests.Session(); S.headers.update({"User-Agent": UA, "Accept-Language": "en"})


def _json(r):
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}")  # on 429 stop and report; do not loop
    t = r.text
    return json.loads(t[t.index("{"):])


def explore(kws, geo, period="today 5-y"):
    req = {"comparisonItem": [{"keyword": k, "geo": geo, "time": period} for k in kws], "category": 0, "property": ""}
    time.sleep(2.5)
    return _json(S.get("https://trends.google.com/trends/api/explore", params={"hl": "en-US", "tz": "0", "req": json.dumps(req)}, timeout=30))["widgets"]


def widget(w, endpoint):  # endpoint: multiline | comparedgeo | relatedsearches
    time.sleep(2.5)
    return _json(S.get(f"https://trends.google.com/trends/api/widgetdata/{endpoint}", params={"hl": "en-US", "tz": "0", "req": json.dumps(w["request"]), "token": w["token"]}, timeout=30))


def series(kws, geo, period="today 5-y"):
    ts = [w for w in explore(kws, geo, period) if w["id"] == "TIMESERIES"][0]
    out = []
    for p in widget(ts, "multiline")["default"]["timelineData"]:
        out.append({"date": dt.datetime.fromtimestamp(int(p["time"]), dt.timezone.utc).date().isoformat(), **dict(zip(kws, p["value"]))})
    return out


def related(kw, geo, period="today 12-m"):
    for w in explore([kw], geo, period):
        if w["id"].startswith("RELATED_QUERIES"):
            d = widget(w, "relatedsearches")["default"]["rankedList"]
            return {"top": [(x["query"], x["value"]) for x in d[0]["rankedKeyword"]], "rising": [(x["query"], x["formattedValue"]) for x in d[1]["rankedKeyword"]]}


def save(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    args = sys.argv[1:]
    GEO = ""
    if "--geo" in args:
        i = args.index("--geo"); GEO = args[i + 1].upper(); del args[i:i + 2]
    if len(args) < 2:
        raise SystemExit(__doc__)
    out, args = args[0], args[1:]
    S.get("https://trends.google.com/", timeout=30)  # picks up the cookie the endpoints need
    os.makedirs(out, exist_ok=True)
    if args and args[0] == "--compare":
        kws = [k.strip() for k in args[1].split(",")]
        for period, tag in (("today 5-y", "5y"), ("today 12-m", "12m")):
            save(os.path.join(out, f"trends-compare-{tag}.csv"), series(kws, GEO, period))
    elif args and args[0] == "--related":
        json.dump(related(args[1], GEO), open(os.path.join(out, f"trends-related-{args[1].replace(' ', '_')}.json"), "w"), indent=1)
    else:
        merged = {}
        for k in args:
            merged[k] = {r["date"]: r[k] for r in series([k], GEO)}
        dates = sorted({d for v in merged.values() for d in v})
        save(os.path.join(out, "trends-singles-5y.csv"), [{"date": d, **{k: merged[k].get(d) for k in merged}} for d in dates])
    print("saved to", out)
