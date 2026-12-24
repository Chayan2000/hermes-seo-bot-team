# GA4 and Search Console checks through the user's signed-in Chrome

Use when the API tools (search_console_*, analytics_*) do not list the property, or when a UI-only report is needed (Page indexing, URL Inspection, GA4 reports).

## Access
- Check every connected Google account via the API tools first (`list_google_accounts`). A property can be missing from them but present in the user's Chrome (GA4 account names often differ from the site, e.g. a parent company).
- Attach once to the user's Chrome over CDP and keep one persistent daemon that runs job files; never reconnect per call (each new attach triggers Chrome's remote-debugging prompt, and the user should not have to accept it again and again).
- Tab ids go stale. Before using a stored tab id, list targets (`Target.getTargets`) and pick the page whose URL contains `search-console` or `analytics.google.com`; attach to that.
- `Failed to find browser context` or `Session with given id not found` while the daemon still answers means the profile's window was closed, not that access was lost. Leave the daemon running. Reopen the page with `subprocess.Popen([<Chrome program>, '--profile-directory=Profile N', url])` from a script, find the new tab with `Target.getTargets`, attach, and confirm the account and page before continuing. No new Allow click is needed. Chain dependent jobs so that a failed attach stops the edit.
- Use `scripts/cdp_daemon.py` + `scripts/run_job.sh` (start the daemon as a background process: in Hermes, terminal `background=true, notify=true`; in other tools, their own background-command option). Tell the user to click Allow in the SAME message that starts it, so they are not left guessing.
- A `connect fail 0: ... HTTP 403` line in `daemon.log` means Allow is still pending; the daemon keeps retrying. Before killing or restarting anything, read `daemon.log` and check for the `ready` file: killing a daemon that has just connected throws away the user's click and forces another prompt. Poll a waiter process before killing it for the same reason.
- After a restart, STATE is empty: run an attach job (`Target.attachToTarget ... flatten=True`, store `STATE['sid']`) first, then requeue the data job from its `.done`/`.stale` source. The daemon script parks leftover `jobs/*.py` from the killed run as `.stale` so they cannot run before the attach.

## GA4
- Property URL stem: `analytics.google.com/analytics/web/#/a<account>p<property>/reports/...`.
- Dated reports open reliably through the explorer form: `.../reports/explorer?params=_u.date00%3DYYYYMMDD%26_u.date01%3DYYYYMMDD&r=<report-id>`. Report ids known to work: `lifecycle-traffic-acquisition-v2` (channels), `all-pages-and-screens`, `top-events`, `user-technology-detail` (browser/device). `tech-browser` and plain non-explorer links for events/tech redirect to Home; do not guess other ids, mark them "not checked".
- Validate every load before saving it: `r` id is in `location.href`, the date label (e.g. `Jan 5 - Jan 5, 2026`) is in the body text, and `Empty Summary Totals` is present (the table rendered). Otherwise wait about 5 s and retry (up to 3 times); save only the text from `Empty Summary Totals` onward, which starts with the totals row.
- Pulling day-by-day data (one navigation per day per report, about 11 s each, so 4 reports x 28 days takes over 20 minutes): write a resumable job that skips keys already saved as ok and rewrites the JSON after every page. Submit it to the daemon and poll the JSON. Never block one foreground terminal call on it, because an interruption kills the call and the daemon, and resuming then needs another Allow click from the user.
- Save the raw JSON in the project's stage `output/` folder (or another folder the user agreed to), never only in the scratch dir. Scratch is pruned after 24 h idle, so an interrupted diagnosis loses its data.

## Traffic decline vs tracking breakage (GA4 "notable changes" drop)
- Pull daily totals from about two weeks before the drop date to two weeks after: sessions by channel, page_view and key-event counts, the affected event (e.g. `begin_checkout`) and page (e.g. the checkout page), purchases/revenue, and the browser split.
- Read it this way: sessions and users flat while one event, page or browser falls on one day points to tracking (tag or checkout-code change, consent, or a Safari/ITP issue). Sessions falling across every channel and page points to a real decline. Purchases or revenue holding while begin_checkout halves points to tracking on that event.
- Parse the saved JSON with `scripts/parse_ga4_daily.py <raw.json> <out.csv> / /checkout ...` (one row per day: sessions by channel, page views per path, named events, per-browser users/events/key events). Then compare the before and after windows in code.
- Check where the drop really starts in the daily series, not only GA4's flagged date: the insight names one day, but the affected event can step down days earlier while sessions and purchases stay normal.
- Compare like with like: weekdays with weekdays (weekend days run lower in the daily series). Ask for backend order counts when GA4 alone cannot settle it.
- Organic-only rule: this is a diagnosis, so all channels may be read. Do not put paid figures in client deliverables.
- Organic work: use the Organic Search row only; see the Organic-only rule in the workflow skill.

## Search Console URL Inspection
- Direct URL `search.google.com/search-console/inspect?resource_id=<encoded property>&id=<encoded page URL>` sometimes works; when it does not, open the property's index page, click the top "Inspect any URL" input with CDP mouse events, `Input.insertText` the URL, press Enter, wait about 20 s, read `document.body.innerText`.
- Read the verdict lines: "URL is on Google" / "URL is not on Google", then "Page indexing" reason, referring sitemaps, referring page, last crawl. "URL is unknown to Google" with no sitemap and no referring page means never discovered: check whether the sitemap lists the URL in a form that redirects (trailing slash) and whether any crawlable page links to it.
- Each inspection is slow and flaky. Retry once, save raw text to the stage's output folder, run long batches as a background job file and poll the saved JSON instead of blocking on one call.
- Pair it with a live fetch of the page (status, robots meta, canonical, title, H1, word count) and the sitemap entry so the verdict has a cause.
