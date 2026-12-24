# Auditing a site that blocks automated fetches

Use when the site (and its robots.txt / sitemap) answers this machine with a bot-check interstitial (title "One moment, please...", HTTP 200, JS reload every few seconds). Googlebot is usually exempt, so Google-side data is still available and is better evidence for indexation anyway.

## Confirm and record the block (once)

- `curl -sS -D - -o body.tmp` on `/`, `/robots.txt`, `/sitemap.xml`, one made-up path: the same 200 HTML on all four = challenge, not content. Save the note to `output/bot_check_note.txt`.
- Do not spoof crawler user-agents, rotate IPs or script past the challenge: it is protection the owner set, and a spoofed UA proves nothing about real crawler access. Wayback and PageSpeed may also 429; do not loop them.

## What still works, in this order

1. **URL Inspection + Sitemaps API** with `scripts/gsc_inspect.py` (read-only; the connector's `webmasters.readonly` scope is enough). Inspect every page that had impressions in the year. Per URL it returns coverage state, robots state, fetch state, last crawl, Google-chosen vs declared canonical, referring sitemap, detected rich-result types. Reading rules:
   - `Page with redirect` + Google canonical on a different URL = the redirect target as Google resolves it; check the target is the right page (a retired product URL can resolve to an unrelated product).
   - `URL is unknown to Google` on a URL that still shows impressions = old/changed URL; low priority unless it has traffic.
   - Only URLs in the verified property can be inspected: the http and non-www variants return 403 on a URL-prefix property. Test hostname variants with the TLS check instead.
   - The per-URL `sitemap` field and the sitemap `indexed` counter are incomplete (indexed is always 0): report "Search Console lists no sitemap for N of M" as a check to repeat once the file is readable, never as proof of omission.
   - Rich-result detection lists only rich-result types. LocalBusiness / Organization markup never appears there, so absence is not proof it is missing; mobile usability returns no verdict.
   - Every inspected page indexed with matching canonicals rules indexation out as the cause of a traffic drop: say so, it redirects the diagnosis.
2. **Hostname/certificate check**: Python `ssl.create_default_context()` handshake to `host:443` for www and apex. A hostname-mismatch error on one variant is a High finding (browsers warn before any redirect can run). Save the result to `output/tls_check_note.txt`.
3. **Titles from Bing**: `web_search` with `site:<domain>` plus topic words (services, products, case studies, blog...) collects titles as Bing indexed them. Label "Bing-indexed snapshot, not live HTML". The `description` field is page text, not the meta description: never length-check it. If the same path appears under both www and non-www with different titles, that is evidence of a host split in Bing, report it with the hostname finding.
4. **GA4**: key events by `eventName`, and organic landing pages with `(not set)` (zero engagement = tracking gap or bots).
5. **Core Web Vitals**: keyless PageSpeed Insights has a small daily quota and 429s quickly; if it fails, list CWV as unverified and ask for the Search Console CWV report or a PSI result. Never rate speed without field or lab data.

## Route that unblocks the live crawl and speed tests: the user's installed Chrome

When the user allows their own browser (or says to use it), a normal Chrome passes the site's challenge by itself, so no evasion is involved. Do this instead of stopping at `partial`:

1. Start a separate Chrome profile with remote debugging (a fresh `--user-data-dir` is required; an already-running default Chrome ignores the flag and the user's tabs stay untouched):
   - Windows: `powershell.exe -NoProfile -Command "Start-Process '<chrome.exe>' -ArgumentList '--remote-debugging-port=9333','--user-data-dir=<scratch>/chrome-dbg','--no-first-run','--new-window','<site home>'"`
   - macOS: `open -na "Google Chrome" --args --remote-debugging-port=9333 --user-data-dir=<scratch>/chrome-dbg --no-first-run <site home>`
   - Linux: `google-chrome --remote-debugging-port=9333 --user-data-dir=<scratch>/chrome-dbg --no-first-run <site home> &`

   Wait ~15 s, then check `curl -s http://127.0.0.1:9333/json` shows the site's title (not "One moment, please...").
2. Crawl with `scripts/chrome_cdp_crawl.py <BASE> <output dir> 9333 <gsc-pages.csv>`: same-origin `fetch()` through the CDP websocket (use the `websockets` package; `websocket-client` is usually absent). It reads sitemaps, fetches every sitemap and GSC URL, and writes pages, links and link-target status CSVs. Hostname variants (http, non-www) cannot be fetched cross-origin: test those by opening a tab per URL via `PUT /json/new?<url>` and reading `Network.loadingFailed` / `Network.requestWillBeSent` (a cert error shows as `net::ERR_CERT_COMMON_NAME_INVALID`). The fetch gets raw HTML, not rendered JS.
3. Speed: `npx --yes lighthouse <url> --port=9333 [--preset=desktop] --only-categories=performance,seo,accessibility,best-practices --output=json --output-path=<name>.json --quiet`, mobile and desktop for the home page and the top 3 traffic pages, run in a background script (about 30 s per run) and summarise with a script. Label it `lab`, one run, from this network/VPN. Lighthouse's own robots.txt audit fetches without the browser's cookies and may report the challenge page as a long list of robots.txt "errors": that is the bot check, not a robots.txt fault.
4. When done, close only the debug Chrome (match `remote-debugging-port=9333` in the process command line) and any crawler window you opened.

Re-derive the whole report afterwards: this route turns most "unverified" checks into verified ones, so move the stage to `complete` if only these checks were missing, and drop the blocker lines.

## Report shape

Status `partial`. List under blockers exactly what unblocks the rest (a Screaming Frog `internal_all.csv` export from an allowed network, or the host allow-listing the audit IP). In the findings, add one on the challenge itself: 200 status on challenged requests makes tools treat the interstitial as a page; recommend the host return 403/503 to challenged requests and confirm Bingbot and AI crawlers are allowed. List every page-level check that stayed unverified (meta descriptions, H1s, live canonicals, internal links, redirect chains, alt text, mixed content, CWV) so nothing is implied as passed.
