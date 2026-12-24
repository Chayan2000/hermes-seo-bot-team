"""Parse GA4 daily report text (saved by a daily explorer pull) into one CSV row per day.

Input JSON: {"YYYYMMDD|<report-id>": {"ok": bool, "text": <innerText from 'Empty Summary Totals' on>}}
for report ids lifecycle-traffic-acquisition-v2, all-pages-and-screens, top-events, user-technology-detail.
Usage: python parse_ga4_daily.py <raw.json> <out.csv> [/page/path ...] [--events ev1,ev2]
Column positions follow GA4's default tables; spot-check one day against the UI before trusting it.
"""
import json, re, csv, sys

args = sys.argv[1:]
RAW, OUT = args[0], args[1]
events = ["begin_checkout", "purchase", "form_start", "form_submit", "session_start"]
if "--events" in args:
    i = args.index("--events"); events = args[i + 1].split(","); args = args[:i] + args[i + 2:]
pages = args[2:] or ["/"]
REPS = ["lifecycle-traffic-acquisition-v2", "all-pages-and-screens", "top-events", "user-technology-detail"]

def num(s):
    s = re.sub(r"\s*\(.*\)$", "", re.sub(r"[$£€,]", "", s.strip()))
    try: return float(s)
    except ValueError: return None

def total(t):
    m = re.search(r"Total\t\s*\n([\d,\.$£€]+)", t); return num(m.group(1)) if m else None

def rows_tab(t):  # '\t1\tName\tv1\tv2...'
    out = {}
    for line in t.split("\n"):
        p = line.split("\t")
        if len(p) > 3 and p[0] == "" and p[1].isdigit(): out[p[2]] = [num(x) for x in p[3:]]
    return out

def rows_events(t):  # event name sits on its own line
    return {m.group(1): num(m.group(2)) for m in re.finditer(r"\t\d+\t\s*\n([a-z_0-9]+)\n\t([\d,]+)", t)}

data = json.load(open(RAW, encoding="utf-8"))
rows = []
for d in sorted({k.split("|")[0] for k in data}):
    txt = {r: (data.get(f"{d}|{r}", {}).get("text", "") if data.get(f"{d}|{r}", {}).get("ok") else "") for r in REPS}
    row = {"date": f"{d[:4]}-{d[4:6]}-{d[6:]}", "complete": all(txt.values())}
    t = txt[REPS[0]]
    if t:
        row["sessions"] = total(t)
        for ch, v in rows_tab(t).items(): row["sessions_" + ch.lower().replace(" ", "_")] = v[0]
        tv = re.findall(r"\n([\d,\.$£€%a-z ]+)\n(?:100% of total|Avg 0%)", t)
        if len(tv) >= 8: row["key_events"] = num(tv[6]); row["revenue"] = num(tv[-1])
    t = txt[REPS[1]]
    if t:
        row["page_views"] = total(t); pg = rows_tab(t)
        for p in pages: row["pv_" + p] = (pg.get(p) or [0])[0]  # top-10 table only: 0 may mean 'not in top 10'
    t = txt[REPS[2]]
    if t:
        ev = rows_events(t)
        for e in events: row["ev_" + e] = ev.get(e, 0)
    t = txt[REPS[3]]
    if t:
        for b, v in rows_tab(t).items():  # users, new users, sessions, eng rate, ..., event count [6], key events [7]
            k = b.lower().replace(" ", "_"); row["users_" + k] = v[0]; row["events_" + k] = v[6]; row["keyev_" + k] = v[7]
    rows.append(row)

fields = []
for r in rows:
    for k in r:
        if k not in fields: fields.append(k)
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
print("days", len(rows), "complete", sum(r["complete"] for r in rows))
