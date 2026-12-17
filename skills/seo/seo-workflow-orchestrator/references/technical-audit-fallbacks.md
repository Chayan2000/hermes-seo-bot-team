# Technical Audit Fallback Patterns

## When to Use
Tech-auditor cannot complete live CWV/schema/mobile measurements due to browser/environment issues.

## Chrome Remote Debugging Failure
**Symptoms:** `browser_exec` fails with `ModuleNotFoundError: No module named 'cdp_use'` or `DevToolsActivePort` file missing.

**Status (verified 2026-12-14): FIXED.** `ModuleNotFoundError: cdp_use` was a packaging bug in Hermes build 2026.8192 (Dec 10-11). Build 2026.8299+ loads the bundled `cdp_use.hpkg` correctly and `browser_exec` works (seo-coordinator ran 40 successful calls on 2026-12-14). Do NOT assume the browser tool is broken and do not repeat old failures from memory: always attempt `browser_exec` first in the current session. Fall back only if a call in THIS session fails, and quote its exact stderr to the user. Never `pip install cdp-use`: the terminal Python (`D:\hermes\tools\python-3.14.9...`) is not the interpreter the browser tool runs on, and the WindowsApps folder is read-only. If it recurs, read `~/.config/browser-harness/tmp/p-*/bu-<session>.log` for the daemon traceback and report the Hermes build number.

**Immediate Fallback:** Screaming Frog SEO Spider (free tier: 500 URLs)
- Path: `C:\Program Files (x86)\Screaming Frog SEO Spider\ScreamingFrogSEOSpider.exe` (Windows)
- Crawl target domain
- Export: Internal HTML, Redirects, Server Errors, Page Titles, Meta Descriptions, H1s, Canonicals, Schema, Sitemaps
- Enable Lighthouse integration for CWV estimates

**Supplementary Checks:**
- Manual PageSpeed Insights: `https://pagespeed.web.dev/analysis?url=<URL>`
- GTmetrix: `https://gtmetrix.com/` (free tier)
- Google Mobile-Friendly Test: `https://search.google.com/test/mobile-friendly`
- Security Headers: `https://securityheaders.com/`
- Schema Validator: `https://validator.schema.org/`
- Google Rich Results Test: `https://search.google.com/test/rich-results`

## Schema Validator Interpretation
The schema.org validator shows **top-level `@type` values only** when a page uses `@graph`. It may display "WebPage + Service" when the page actually has `@graph: [WebPage, ImageObject, BreadcrumbList, WebSite, Organization, Service]`. Do not report schema as missing based on the validator display alone.

**To get accurate schema state**, use the browser tool to extract the full JSON-LD directly:
```javascript
// In browser_exec:
const blocks = document.querySelectorAll('script[type="application/ld+json"]');
return Array.from(blocks).map(b => JSON.parse(b.textContent));
```
This returns the full `@graph` array and reveals all schema types including those inside `@graph`.

**Organization schema completeness check**: Even when Organization schema is present, verify these fields exist:
- `address` (PostalAddress with streetAddress, addressLocality, addressRegion, addressCountry)
- `foundingDate`
- `contactPoint`
- `description`
- `sameAs` (LinkedIn, relevant industry regulators or trade bodies)
Missing these fields reduces Knowledge Panel eligibility even if the type is detected.

## Reporting Unverified Findings
When live measurement blocked:
1. Mark finding status as "UNVERIFIED" or "BLOCKED"
2. Note blocker in `evidence` field (e.g., "Chrome timeout — using Screaming Frog + sitemap analysis")
3. Provide hypothesis-based recommendation with severity
4. Add to `technical_carry_overs` in next stage for post-fix verification

## GA4 Property Check via MCP (Google Search Analytics)
When GA4 access is needed for traffic baselines, conversion events, or GSC alignment:

**MCP Tool**: `mcp__google_search_analytics__analytics_report`

**Property Check**:
```json
{
  "calls": [{
    "name": "mcp__google_search_analytics__analytics_report",
    "arguments": {
      "property": "properties/XXXXXXXXXX",
      "dimensions": ["sessionDefaultChannelGrouping"],
      "metrics": ["sessions", "totalUsers", "screenPageViews"],
      "date_ranges": [{"start_date": "2024-11-01", "end_date": "2025-11-30"}]
    }
  }]
}
```

**Conversion Events Audit**:
```json
{
  "calls": [{
    "name": "mcp__google_search_analytics__analytics_report",
    "arguments": {
      "property": "properties/XXXXXXXXXX",
      "dimensions": ["eventName"],
      "metrics": ["eventCount"],
      "date_ranges": [{"start_date": "2024-11-01", "end_date": "2025-11-30"}]
    }
  }]
}
```

**Key Checks**:
- GA4 ↔ GSC link status (Admin → Property → Search Console Links)
- Enhanced ecommerce events (`view_item`, `add_to_cart`, `begin_checkout`, `purchase`)
- Lead events (`generate_lead`, `contact_form_submit`, `phone_click`)
- Event naming consistency (no typos like `using_serach`)

**Output**: Channel breakdown, event inventory, link status — all in plain text for report inclusion.

## Example Carry-Over Entry
```json
{
  "TC-001": {
    "finding": "Homepage load timeout",
    "severity": "High",
    "verified": "False (Chrome timeout blocked measurement)",
    "next_action_needed": "Schedule PageSpeed + GTmetrix audit once server/CDN fixed"
  }
}
```

## Screaming Frog Limitations
- Free tier: 500 URLs max
- No JavaScript rendering in free version
- CWV from Lighthouse integration is simulated, not field data
- Cannot measure actual user Core Web Vitals (CrUX)

**Workaround:** If site >500 URLs, prioritize: homepage, service pages, insights/reports, contact, key landing pages. Use `Configuration > Spider > Limit Crawl Depth` or `Configuration > Include/Exclude` patterns.
