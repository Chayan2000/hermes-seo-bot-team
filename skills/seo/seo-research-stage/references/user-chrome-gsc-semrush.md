# Reading GSC / Semrush from the user's own Chrome session

Use when the property is not in any connected Google account but the user's Chrome is signed in (they may name a Chrome profile), or when Semrush is only reachable through a tab they are signed in to. Report-only: read data, never change settings.

## Attach once

1. Chrome writes `DevToolsActivePort` (port + browser ws path) in its user data folder when remote debugging is enabled (Windows `%LOCALAPPDATA%/Google/Chrome/User Data`, macOS `~/Library/Application Support/Google/Chrome`, Linux `~/.config/google-chrome`). Read the 2nd line and connect with `websockets` to `ws://127.0.0.1:<port><path>` (`/json/version` over HTTP does not answer).
2. Chrome shows an **"Allow remote debugging?"** dialog on EVERY new connection, and the handshake times out or returns 403 until the user clicks Allow. So never open a connection per tool call: start ONE detached background process (a daemon, run with a Python that has the `websockets` package) that holds the connection and executes job files dropped in a `jobs/` folder, writing `<job>.out`. Tell the user a single Allow is needed, then drive everything through the daemon. Ready-made daemon, job runner and restart rules: `seo-pilot-workflow` → `scripts/cdp_daemon.py`, `scripts/run_job.sh`, `references/chrome-ga4-gsc-checks.md` (Access).
3. `Target.getTargets` lists all tabs across profiles. Use `Target.attachToTarget` with `flatten:true` on the tab already signed in. `Target.createTarget` without a `browserContextId` opens the tab in the DEFAULT profile/account (GSC shows "you don't have access"), so pass the `browserContextId` of the signed-in tab, or navigate that tab with `Page.navigate` and say you did. When the user names a profile folder, get its account from `Local State` in the user data folder (`profile.info_cache`) and confirm the signed-in account on the page. One daemon connection covers every open profile, so a second profile needs no new Allow click. Do not read or touch the user's other tabs (mail, docs, chat).

## GSC Performance via the UI

- URL: `https://search.google.com/search-console/performance/search-analytics?resource_id=<encoded property>&hl=en&num_of_months=16&metrics=CLICKS%2CIMPRESSIONS%2CCTR%2CPOSITION&breakdown=page|query|country|device|date`. Headline totals come from the summary tiles (`Total clicks`...), not from summed rows.
- Set rows per page: real mouse click (`Input.dispatchMouseEvent` pressed+released at the element centre; JS `.click()` is ignored) on `[aria-label="Number of rows per page"]`, then on `[role=option][data-value="500"]`.
- Read rows with `tr` -> `td` innerText. Page cells carry a suffix ("Copy URL to clipboard Open in new tab Inspect URL"): strip it. Pagination via the "Next page" aria-label button repeats rows: ALWAYS dedupe by the first cell and check the count against the "1-N of M" pager text. The UI caps queries at 1,000 rows.
- Save raw rows to JSON as you go (a project folder, or scratch until the user names one).

## Page indexing (why pages aren't indexed)

Navigate the signed-in tab to `https://search.google.com/search-console/index?resource_id=<encoded property>&hl=en`; the summary shows Indexed vs Not indexed counts and a reason table. For each reason: reload that page, click the `tr`/`[role=row]` whose text starts with the reason (JS click works here), wait ~7 s, then read rows containing the domain and page with the "Next" aria-label until it is disabled. Each row ends with a private-use icon character followed by the last-crawled date: strip `[\ue000-\uf8ff].*` from the URL and take the date from the row text ("N/A" = never crawled). Check the per-reason row counts against the report's page counts before analysing.

## GA4 through the signed-in Chrome

Use when `analytics_properties` does not list the site under any connected account. Open a NEW tab on `https://analytics.google.com/analytics/web/` (`Target.createTarget` is fine here: it opens in the signed-in profile; the first `ev` after a bare navigate can return `None` while the page redirects, so wait ~15 s and retry in a fresh tab). The home page opens on whichever property was used last, usually an unrelated one: say so and never report its numbers.

- Find the property: click the account/property picker (real mouse click near the top-left), then type the site name into its search box. A search that finds nothing is not proof it is absent: the box needs a real click, a select-all, then `Input.insertText`, and text left over from the previous query corrupts the next one. When a search navigates straight to a property, read the URL: `#/a<account>p<property>/...`.
- Open reports by URL with the date range in `params`: `https://analytics.google.com/analytics/web/#/a<A>p<P>/reports/explorer?params=_u.date00%3D<YYYYMMDD>%26_u.date01%3D<YYYYMMDD>&r=<report>`. Working `r` values: `lifecycle-traffic-acquisition-v2` (channel table), `all-pages-and-screens`, `landing-page`, `user-demographics-detail` (country). Unknown `r` values silently redirect to `reports/intelligenthome`: check `location.href` after each load and discard text from a redirect. Date params written with unescaped `&` are dropped (the report falls back to the last 28 days).
- Read `document.body.innerText`: the table follows the `Total` row, one `\t`-separated row per entry; 'Key events', 'Total revenue' and session key-event rate are in the same table.
- Admin: `#/a<A>p<P>/admin/streams/table/` shows the stream URL and 'Receiving traffic'. Other admin paths redirect home; do not guess them.
- Tag check without GA4 access: fetch the site's HTML for `GTM-XXXX`, then fetch `https://www.googletagmanager.com/gtm.js?id=GTM-XXXX` and grep for `G-` (GA4) and `AW-` (Ads) IDs. This confirms the tags exist, not that they belong to a given stream.
- What to report: channel mix with sessions, key-event rate and revenue per channel (on a mostly paid site, organic gains are extra growth), which landing page the ads use, conversion rate of the organic landing pages versus that page, GA4's own home-page insights (sudden drops on a date), and country split. A linked Ads account name often shows in GA4 recommendations even when you cannot open Ads.

## Semrush through the user's signed-in tab

If the tab shows a login page, ask the user to sign in; never read or type the password. Then navigate the same tab to e.g. `https://www.semrush.com/analytics/organic/positions/?db=<cc>&q=<domain>&searchType=domain` and read `document.body.innerText`. Label as `Semrush, <db>, <date>`.

### Competitor keyword scrape

- `.../analytics/organic/competitors/?db=<cc>&q=<domain>&searchType=domain` lists organic competitors (common keywords, traffic). Note when the SERP is dominated by official/government sites rather than commercial rivals.
- For each competitor loop `.../organic/positions/?db=<cc>&q=<competitor>&searchType=domain`, wait ~13 s, save the text after the header word `Sortable` to JSON, then parse in Python: a row is `keyword`, intent letter (I/N/C/T), position, optional change, traffic, traffic %, volume, KD, URL. Volumes above 999 are rounded (`1K`): treat as approximate. A domain returning only a few characters of text failed to load: check lengths and retry it.
- Semrush traffic estimates for small sites can be a fraction of GSC clicks: use GSC for traffic, Semrush only for keyword and competitor discovery.
- A transient handshake error (timeout/403) right after the user allowed debugging is retried a few times before calling it blocked.

## Live Google SERP check for competitor references

Semrush competitor lists do not show who ranks for a specific page keyword. Through the same daemon: `Target.createTarget` a Google tab (the default profile is fine here, no login needed), loop `https://www.google.com/search?q=<kw>&gl=<cc>&hl=en&num=10&pws=0`, wait ~5 s, read `#rso a:has(h3)` (href + h3 text, skip google.com links), wait ~4 s between queries, stop on `/sorry` or captcha text, close the tab. Keep it to about 20 queries. Save raw JSON, classify each domain (official body, competitor business, guide, forum/video) with a hand-kept domain list, and label `Live Google, gl=<cc>, <date>, first N results`. A phrase can carry several meanings, so check from the results that the intent matches the client's service before trusting its volume.
