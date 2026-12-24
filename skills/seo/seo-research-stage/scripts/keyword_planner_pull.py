"""Pull Keyword Planner metrics for a keyword list and save them to disk (run from the terminal, system Python).

Usage: python keyword_planner_pull.py <keywords.txt|keyword-map.csv> <out_dir> <country_code> [--ideas seed1,seed2,...]

Why a script: google_keyword_planner MCP calls return 12 monthly values per keyword inline (huge) and nothing is saved.
This starts a Keyword Planner MCP server you have installed (this repo does not include one) over stdio JSON-RPC, batches 20 keywords per call, and writes keyword-planner-<cc>-raw.json + keyword-planner-<cc>.csv.
Set KEYWORD_PLANNER_MCP to its start command, e.g. "node /path/to/server/index.js" (quote a path that has
spaces), and put its Google Ads credentials in the environment. The server must offer get_historical_metrics
and get_keyword_ideas.
"""
import sys, os, json, shlex, subprocess, csv

# forward slashes work on Windows too; shlex would drop single backslashes
SERVER = shlex.split(os.environ.get("KEYWORD_PLANNER_MCP", "").replace("\\", "/"))


def load_keywords(path):
    if path.endswith(".csv"):
        with open(path, encoding="utf-8") as f:
            return [r["keyword"] for r in csv.DictReader(f)]
    return [l.strip() for l in open(path, encoding="utf-8") if l.strip()]


def main():
    if len(sys.argv) < 4 or sys.argv[3].startswith("--"):
        raise SystemExit(__doc__)
    if not SERVER:
        raise SystemExit("KEYWORD_PLANNER_MCP is not set: put your Keyword Planner MCP server's start command in it")
    kw_path, out = sys.argv[1], sys.argv[2]
    cc = sys.argv[3].upper()
    seeds = sys.argv[sys.argv.index("--ideas") + 1].split(",") if "--ideas" in sys.argv else []
    os.makedirs(out, exist_ok=True)
    kws = load_keywords(kw_path)
    p = subprocess.Popen(SERVER, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", env=os.environ.copy())

    def send(m):
        p.stdin.write(json.dumps(m) + "\n"); p.stdin.flush()

    def recv(i):  # skips log lines and notifications
        while True:
            line = p.stdout.readline()
            if not line:
                raise RuntimeError("the Keyword Planner server closed: run its start command by hand to see why")
            try:
                m = json.loads(line)
            except ValueError:
                continue
            if isinstance(m, dict) and m.get("id") == i:
                if "error" in m:
                    raise RuntimeError(m["error"])
                return m

    def call(i, name, args):
        send({"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {"name": name, "arguments": args}})
        return json.loads(recv(i)["result"]["content"][0]["text"])

    send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "seo-pilot", "version": "1"}}}); recv(1)
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    raw = []
    for i in range(0, len(kws), 20):
        d = call(10 + i, "get_historical_metrics", {"keywords": kws[i:i + 20], "country_code": cc})
        raw += d.get("metrics", [])
    json.dump(raw, open(os.path.join(out, f"keyword-planner-{cc.lower()}-raw.json"), "w"), indent=1)
    rows = []
    for m in raw:
        mv = {f"{x['month'][:3].title()}-{x['year']}": int(x["monthly_searches"]) for x in m.get("monthly_search_volumes", [])}
        rows.append({"keyword": m["keyword"], "kp_avg_monthly_searches": int(m["avg_monthly_searches"]), "kp_competition": m.get("competition"),
                     "kp_competition_index": m.get("competition_index"), "kp_low_cpc_as_returned": m.get("low_cpc_usd"), "kp_high_cpc_as_returned": m.get("high_cpc_usd"), **mv})
    if rows:
        fields = list(dict.fromkeys(k for r in rows for k in r))  # a keyword with no data has no month columns
        with open(os.path.join(out, f"keyword-planner-{cc.lower()}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    returned = {r["keyword"].lower() for r in rows}
    print(len(rows), "rows for", len(kws), "keywords; no row for:", [k for k in kws if k.lower() not in returned])
    if seeds:
        ideas = []
        for j in range(0, len(seeds), 5):
            ideas += call(900 + j, "get_keyword_ideas", {"keywords": seeds[j:j + 5], "country_code": cc, "limit": 150}).get("ideas", [])
        json.dump(ideas, open(os.path.join(out, f"keyword-planner-{cc.lower()}-ideas-raw.json"), "w"), indent=1)
        print(len(ideas), "ideas saved")
    p.terminate()


if __name__ == "__main__":
    main()
