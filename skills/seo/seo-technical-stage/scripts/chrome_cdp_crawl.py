"""Crawl a site from inside a real Chrome window (remote-debugging port) with same-origin fetch().
Use when curl / Screaming Frog / the automation browser only get a bot-check page but a normal Chrome loads the site.
The browser passes the site's own check; nothing is spoofed. Read-only GETs, polite delay.

Usage: python chrome_cdp_crawl.py <BASE e.g. https://www.example.com> <output dir> [port=9333] [extra_urls.csv with a 'url' column]
Prereq: Chrome started with --remote-debugging-port=<port> --user-data-dir=<fresh dir> and one tab already on BASE.
Needs: pip install pandas websockets (websocket-client is NOT used).
Outputs: sitemap-urls.csv, sitemap-raw.json, crawl-pages.csv, crawl-links.csv, crawl-targets-status.csv
"""
import asyncio, json, re, sys, urllib.request, pandas as pd, websockets

BASE = sys.argv[1].rstrip("/"); O = sys.argv[2].rstrip("/\\") + "/"
PORT = sys.argv[3] if len(sys.argv) > 3 else "9333"
EXTRA = sys.argv[4] if len(sys.argv) > 4 else None

def ws_url():
    for t in json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json")):
        if t["type"] == "page" and t["url"].startswith(BASE): return t["webSocketDebuggerUrl"]
    raise SystemExit("open a tab on BASE in the debug Chrome first")

class C:
    def __init__(s, ws): s.ws = ws; s.i = 0
    async def ev(s, expr, timeout=60):
        s.i += 1
        await s.ws.send(json.dumps({"id": s.i, "method": "Runtime.evaluate", "params": {"expression": expr, "awaitPromise": True, "returnByValue": True}}))
        while True:
            m = json.loads(await asyncio.wait_for(s.ws.recv(), timeout))
            if m.get("id") == s.i:
                r = m["result"]
                if "exceptionDetails" in r: raise RuntimeError(str(r["exceptionDetails"])[:300])
                return r["result"].get("value")

JS_PAGE = r"""(async (u) => { const out = {url: u};
 try { const r = await fetch(u, {redirect:'follow', credentials:'include'});
  out.status = r.status; out.final_url = r.url; out.redirected = r.redirected; out.content_type = r.headers.get('content-type');
  out.x_robots = r.headers.get('x-robots-tag'); out.cache_control = r.headers.get('cache-control'); out.content_encoding = r.headers.get('content-encoding');
  const html = await r.text(); out.html_bytes = html.length;
  if (/text\/html/.test(out.content_type || '')) {
   const d = new DOMParser().parseFromString(html, 'text/html'); const q = s => d.querySelector(s);
   out.challenge = /One moment, please/i.test(html) && !q('h1');
   out.title = d.title || ''; out.meta_desc = (q('meta[name=description]')||{}).content || ''; out.canonical = (q('link[rel=canonical]')||{}).href || '';
   out.meta_robots = (q('meta[name=robots]')||{}).content || ''; out.viewport = !!q('meta[name=viewport]'); out.lang = d.documentElement.lang || '';
   out.h1 = [...d.querySelectorAll('h1')].map(x => x.textContent.trim().replace(/\s+/g,' ')); out.h2 = [...d.querySelectorAll('h2')].map(x => x.textContent.trim().replace(/\s+/g,' '));
   const body = d.body ? d.body.cloneNode(true) : null; if (body) { body.querySelectorAll('script,style,noscript,nav,header,footer').forEach(n => n.remove()); out.words = (body.textContent.match(/\S+/g)||[]).length; }
   const imgs = [...d.querySelectorAll('img')]; out.img_count = imgs.length; out.img_no_alt = imgs.filter(i => !(i.getAttribute('alt')||'').trim()).length;
   out.img_no_dims = imgs.filter(i => !i.getAttribute('width') || !i.getAttribute('height')).length;
   out.hreflang = d.querySelectorAll('link[rel=alternate][hreflang]').length;
   const types = []; d.querySelectorAll('script[type="application/ld+json"]').forEach(s => { try { const walk = o => { if (Array.isArray(o)) o.forEach(walk); else if (o && typeof o === 'object') { if (o['@type']) types.push([].concat(o['@type']).join('/')); Object.values(o).forEach(walk); } }; walk(JSON.parse(s.textContent)); } catch(e) { types.push('INVALID_JSON'); } });
   out.schema_types = [...new Set(types)];
   out.mixed = [...d.querySelectorAll('[src],[href]')].filter(e => /^http:\/\//i.test(e.getAttribute('src') || e.getAttribute('href') || '')).length;
   out.links = [...d.querySelectorAll('a[href]')].map(a => ({h: new URL(a.getAttribute('href'), r.url).href, t: a.textContent.trim().replace(/\s+/g,' ').slice(0,80), nofollow: /nofollow/.test(a.rel)})).filter(l => /^https?:/.test(l.h));
  }
 } catch (e) { out.error = String(e).slice(0,200); }
 return JSON.stringify(out); })(%s)"""
JS_STATUS = r"""(async (u) => { try { const r = await fetch(u, {redirect:'follow', credentials:'include'}); return JSON.stringify({url:u, status:r.status, final:r.url, redirected:r.redirected}); } catch(e) { return JSON.stringify({url:u, status:0, error:String(e).slice(0,100)}); } })(%s)"""

async def main():
    async with websockets.connect(ws_url(), max_size=64 * 2**20) as ws:
        c = C(ws)
        sm = json.loads(await c.ev("(async()=>{const f=async u=>{const r=await fetch(u);return {s:r.status,t:await r.text()}};return JSON.stringify({robots:await f('/robots.txt'),index:await f('/sitemap_index.xml')})})()"))
        children = re.findall(r"<loc>([^<]+)</loc>", sm["index"]["t"]) or []
        if not children:  # no sitemap_index.xml: /sitemap.xml may be a plain sitemap or an index
            sm["index"] = json.loads(await c.ev("(async()=>{const r=await fetch('/sitemap.xml');return JSON.stringify({s:r.status,t:await r.text()})})()"))
            is_index = "<sitemapindex" in sm["index"]["t"]
            children = re.findall(r"<loc>([^<]+)</loc>", sm["index"]["t"]) if is_index else [BASE + "/sitemap.xml"]
        urls = {}
        for ch in children:
            t = json.loads(await c.ev("(async()=>{const r=await fetch(%s);return JSON.stringify({s:r.status,t:await r.text()})})()" % json.dumps(ch)))
            for blk in re.findall(r"<url>(.*?)</url>", t["t"], re.S):
                loc = re.search(r"<loc>([^<]+)</loc>", blk); lm = re.search(r"<lastmod>([^<]+)</lastmod>", blk)
                if loc: urls[loc.group(1)] = {"sitemap": ch.rsplit("/", 1)[-1], "lastmod": lm.group(1) if lm else ""}
        json.dump({"robots_status": sm["robots"]["s"], "robots_txt": sm["robots"]["t"], "children": children}, open(O + "sitemap-raw.json", "w"), indent=1)
        pd.DataFrame([{"url": u, **v} for u, v in urls.items()]).to_csv(O + "sitemap-urls.csv", index=False)
        seeds = set(urls) | {BASE + "/"}
        if EXTRA: seeds |= set(pd.read_csv(EXTRA).url)   # e.g. GSC pages with impressions
        seeds = sorted(seeds); rows, links = [], []
        for n, u in enumerate(seeds, 1):
            r = json.loads(await c.ev(JS_PAGE % json.dumps(u), 90))
            for l in r.pop("links", []) or []: links.append({"source": u, "target": l["h"], "anchor": l["t"], "nofollow": l["nofollow"]})
            rows.append(r); await asyncio.sleep(0.4)
            if n % 10 == 0: print("crawled", n, "/", len(seeds), flush=True)
        df = pd.DataFrame(rows)
        for col in ("h1", "h2", "schema_types"):
            if col in df: df[col + "_n"] = df[col].map(lambda x: len(x) if isinstance(x, list) else None); df[col] = df[col].map(lambda x: " | ".join(x) if isinstance(x, list) else x)
        df["in_sitemap"] = df.url.isin(urls); df["title_len"] = df.title.fillna("").str.len(); df["meta_len"] = df.meta_desc.fillna("").str.len()
        df.to_csv(O + "crawl-pages.csv", index=False); L = pd.DataFrame(links); L.to_csv(O + "crawl-links.csv", index=False)
        host = re.escape(BASE.split("//")[1].replace("www.", ""))
        internal = L[L.target.str.contains(r"^https?://(?:www\.)?" + host, regex=True)].target.str.split("#").str[0].unique()
        todo = [t for t in internal if t not in set(seeds)]; res = []
        for t in todo: res.append(json.loads(await c.ev(JS_STATUS % json.dumps(t), 60))); await asyncio.sleep(0.25)
        pd.DataFrame(res).to_csv(O + "crawl-targets-status.csv", index=False)
        print("pages", len(df), "links", len(L), "extra targets", len(todo))

asyncio.run(main())
