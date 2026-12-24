---
name: seo-technical-stage
description: "Technical stages: crawl and indexation, sitemaps, robots, redirects, canonicals, schema, Core Web Vitals, pre-publish checks."
author: Chayan Sarkar
license: MIT
---

# SEO Technical Stage

The method the team's tech-auditor used, written for one agent working in stage folders (`seo-pilot-workflow`). Technical audits produce a lot of raw data: **keep it in files, not in the conversation.** Write a script that fetches and parses, saves CSV/JSON to `output/`, and prints only counts and the top rows. Then read back the parts you need.

## Data gathering, in this order

1. **Sitemap first**: fetch `/sitemap.xml` (and child sitemaps / `robots.txt` `Sitemap:` lines). Save `sitemap-urls.csv` (url, lastmod, source sitemap). This is the URL inventory: audit **every** URL in it unless the user limits scope.
2. **robots.txt**: save it; note disallowed paths that match sitemap URLs, and blocked CSS/JS.
3. **Per-URL fetch** (script, 0.3-0.5 s between requests, honest User-Agent such as `Mozilla/5.0 (compatible; SEO-audit)`: some hosts block scripts that claim to be Chrome. If you get a 403 or a "Checking your browser" page, that is bot protection, not a site fault: record it, do not audit the challenge page, and ask the user to allow the audit or supply a crawl export. Use a 10-15 s timeout, follow redirects but record the chain). Save `pages.csv`:
   `url | status | final_url | redirect_hops | ttfb_ms | canonical | meta_robots | x_robots_tag | title | title_len | meta | meta_len | h1_count | h1 | lang | hreflang_count | jsonld_types | og_type | word_count | internal_links_out`
   Extract JSON-LD by parsing every `<script type="application/ld+json">` block, including items inside `@graph`.
4. **Browser** (`browser_exec`, the user's Chrome session) only when you need JavaScript-rendered content or screenshots. Try it first in this session; if a call fails, quote the exact error and fall back to the fetch script. Never install packages to "fix" the browser tool. If fetch scripts and the automation browser only get a bot-check page, ask the user to allow the installed Chrome route in `references/blocked-site-audit.md` (`scripts/chrome_cdp_crawl.py` + Lighthouse): it reads the live HTML and measures speed in a normal Chrome window.
5. **GSC** (google_search_analytics MCP): indexing coverage is not in the Search Analytics API, so run `scripts/gsc_inspect.py` (URL Inspection + Sitemaps API through the connector's own credentials) for coverage state, Google vs declared canonical, last crawl and submitted sitemaps on every page with impressions. If it cannot run, use what the connector gives: pages with impressions vs sitemap URLs (sitemap URLs with zero impressions over 3 months are indexation suspects, not proof).
5b. **Search Console Experience, Security and Links reports** (user's Chrome tab, same persistent connection): open Security & Manual Actions (manual actions, security issues), Core Web Vitals, HTTPS and Links, and record each result with the date. The HTTPS report URL may return a Google 404 when the property has no HTTPS data, so verify HTTPS yourself (http->https and www->non-www redirect codes, HSTS header). The Links page's four `MORE` links open `links/drilldown?type=EXTERNAL|DOMAIN|ANCHOR_TEXT|INTERNAL`: read the hrefs from the page and navigate to them (guessed URLs 404). Treat a handful of external links from a preview-hosting address as a possible staging copy to ask the owner about, not proof.
5c. **Internal link check for money pages**: crawl the sitemap's main-language pages, count inbound internal links per target URL, and report pages that matter (hubs, top articles) with near-zero links from the homepage/menu, especially when they are crawled- or discovered-not-indexed. Say the cause is unproven.
6. **Core Web Vitals**: field data (CrUX via PageSpeed Insights API or `https://pagespeed.web.dev/` result for the URL) labelled `field` with date; Lighthouse lab results labelled `lab`. Never present lab numbers as user experience. If you cannot get either, say so. Search Console often says "not enough usage data" for a small site while PageSpeed Insights still shows origin-level field data: open `https://pagespeed.web.dev/analysis?url=<url>&form_factor=mobile` in the user's Chrome and read the field block (if two different pages show identical INP/CLS/TTFB it is origin data; say so). The PSI API without a key returns 429; use the web UI. Measure TTFB with `curl -w "%{time_starttransfer}"` (3 runs) and label it a one-machine lab snapshot next to the field figure; a `Cache-Control: no-store` header on public pages is worth noting.
7. **GA4 events** (when conversions matter to the job): run an `analytics_report` with the `eventName` dimension; list which key events exist (form_submit, generate_lead, phone_click, purchase...). Missing events are a finding because nothing else can be measured without them.

## Checks and what to report

| Area | Report when | Typical severity |
|---|---|---|
| Status codes | 4xx/5xx on sitemap URLs or internal links; soft 404s | Critical-High |
| Redirects | Chains (2+ hops), loops, sitemap URLs that redirect, internal links to redirects | High-Medium |
| Canonicals | Missing, pointing to another URL without reason, pointing to a redirect/404, conflicting with sitemap | High |
| Indexability | `noindex` on pages that should rank; indexable thin/tag/filter/search pages | Critical-Medium |
| Sitemap | Non-200, non-canonical or noindex URLs inside it; important pages missing from it; stale lastmod | Medium |
| robots.txt | Blocks important paths or rendering resources | Critical-High |
| Duplicates | Duplicate titles/metas/H1s across URLs, case or trailing-slash variants | High-Medium |
| Schema | Invalid JSON, missing required properties for the rich result, wrong type for the page, self-serving Review markup on LocalBusiness | Medium |
| International | hreflang without return tags, wrong codes, missing x-default | High |
| Speed / CWV | Field LCP > 2.5 s, INP > 200 ms, CLS > 0.1; very slow TTFB (> 1.8 s). TTFB up to 800 ms is good: never rate it Critical. Use only these thresholds and say whether data is field or a single lab fetch | High-Medium |
| Mobile | Missing viewport meta; content hidden on mobile | High |
| Security | HTTP pages, mixed content, www/non-www or http/https not consolidating | High |

For every finding: the affected URLs (count + file listing them), the evidence file and row, plain-language "why this matters", and the exact fix as text for the developer (the redirect map rows, the canonical tag, the full JSON-LD block, the robots line). The audit describes the fix; apply it only when the user asks, under "Website edits and other actions" in your system prompt.

## Schema deliverable

For pages that need schema: the current JSON-LD (as extracted) and the complete suggested JSON-LD block, using only facts confirmed on the site or by the client. Leave out what you cannot confirm (opening hours, ratings, founding date) and say "client to confirm". Match the site's existing pattern: reuse its Organization `@id` as `provider`, and list only services named on that page.

Validate every block in code before delivery: POST form field `html` (the full script tag) to `https://validator.schema.org/validate`, drop the characters before the first `{`, and require `totalNumErrors` 0 and `numObjects` 1. A `mainEntityOfPage` holding only an `@id` shows up as a second untyped object, so leave it out of Service blocks. Re-validate after any edit. The validator rate-limits scripts (HTTP 429), so send blocks one at a time with pauses. If it still refuses, check locally (block parses as JSON, required fields present, price equals the page, image URLs return 200, no placeholders), say the online validation was not run, and list Google's Rich Results Test as a step after publishing.

Once schema is live, run that test yourself through the user's Chrome connection; it needs no login. Open one background tab without a `browserContextId`, load `https://search.google.com/test/rich-results?hl=en&url=<encoded page URL>` per page, and poll the body text for "valid items detected", "No items detected" or an error (up to about 90 seconds). Test one page before looping, save each result to JSON, stop on a captcha, and close the tab. Report "non-critical issues" as optional suggestions, not failures.

Shop product pages (Product + Offer):
- Read name, SKU, price, image and description facts from the live page in code. Assert that the schema price equals the visible price, and set `valueAddedTaxIncluded` to match the page's VAT wording.
- `availability` is a claim about stock. When the page shows no stock status, read the shop's own stock field if you have admin access (WooCommerce `_stock_status`); otherwise write `InStock` only with a "client to confirm" note above the code.
- Scan every product page's existing schema, not only this month's: hand-pasted blocks repeat the same faults (missing `availability`, `REPLACE...` text in URLs or images, invented SKUs, old slugs). Fix the planned pages in the document and save the rest as a CSV.
- For a fix, give the whole corrected block and say to delete the old one first, so the page does not carry two Products.
- Supply each block as its own `.txt` file beside the Word document, because Word can alter quotes and line breaks when code is copied.

Also check the `url` and `@id` in schema already on the site: they often keep an old slug that now redirects. Give the exact lines to change.

Name where the block goes in this site's own setup (header-code plugin, Elementor Custom Code, page widget) after checking how its existing schema is added. When the user asks you to add it on a WordPress site, follow `seo-pilot-workflow` -> `references/wordpress-live-edits.md`, Schema snippets.

The schema.org validator display shows only top-level types: check `@graph` contents yourself before calling schema missing.

## pre-publish-check (New Page Launch)

For a planned page (no live URL yet): the brief's title/meta pass the `meta` gate, the target URL slug is clean and not already used or redirected, the page will be in the sitemap, canonical self-referencing, schema block ready, internal links from named existing pages. Output a checklist file.

## Pitfalls (learned on the team)

- A site timing out on fetch but loading in Chrome is still a speed finding: record both states.
- When the homepage fails, audit what you can (sitemap, headers, other pages) and mark the blocked parts "unverified" rather than leaving them out. If the cause is a bot-check page, follow `references/blocked-site-audit.md` (Google-side data, TLS check, Bing titles) instead of retrying fetch tools, and never spoof a crawler user-agent to get past it.
- Don't spend time setting up crawler tools with licence or headless problems; the fetch script and sitemap cover most audits. Screaming Frog's headless CLI needs a licence file, and its GUI crawl gets the same bot-check page as curl, so when the user names Screaming Frog on a challenged site, try the GUI once (one URL crawled and a title like "One moment, please..." = blocked), then switch to the Chrome route instead of tuning it.
- GTM present does not mean GA4 is configured or events fire. Without account access, fetch the public `https://www.googletagmanager.com/gtm.js?id=GTM-XXXX` and read its tags and triggers: it shows whether any GA4 event tag exists and what fires each conversion tag. Report it as the published container only.
- A technical issue is not proof it caused a ranking drop; say "possible cause, unverified" unless the data shows the link.
- Large sites: if more than ~500 URLs, run the fetch script in batches, writing to the same CSV, and summarise from the CSV.
- A site that serves a "One moment, please..." challenge to curl, Screaming Frog (GUI crawl finds 1 URL; its headless CLI also needs a licence file) and the automation browser may load normally in the user's installed Chrome. Start Chrome with a separate `--user-data-dir` and `--remote-debugging-port`, then crawl with same-origin `fetch()` through the DevTools protocol (read-only GETs, ~0.4 s apart) and run `npx lighthouse <url> --port=<port>` against that Chrome. Close that Chrome window afterwards. PageSpeed Insights web UI and API may still fail from a VPN IP: say so, label Lighthouse output as lab data.
- Test both hostnames with a TLS handshake, not just the www page that Google reports: a certificate that covers only one host breaks every link or typed address on the other, and Google's canonical hides it.
- Lighthouse 13 renamed its audits (`lcp-breakdown-insight`, `lcp-discovery-insight`, `image-delivery-insight`, `render-blocking-insight`, `font-display-insight`); read those ids, not the old `uses-*` ones, and note that a hero set as a CSS background on a page-builder container fails "LCP request discovery" (late-found, no fetchpriority).
- Read robots.txt `Sitemap:` lines one by one. Unknown `.php` files listed there are often left by a past hack: check their status, scan crawled pages for spam words, and report it as a possible cause that needs a security scan, not as proof.
- Look for `staging.` and other subdomains in search results, and for old and new versions of the same page both live after a redesign (`/about/` and `/about-us/`).
- FAQ markup is not expected to give an ordinary business site FAQ dropdowns in Google, and Google shows no stars for reviews a business publishes about itself. Say so when proposing either, so the client does not expect them.
