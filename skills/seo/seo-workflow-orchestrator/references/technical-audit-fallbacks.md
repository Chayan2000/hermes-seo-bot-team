# Technical Audit Fallback Patterns

## When to Use
Tech-auditor cannot complete live CWV/schema/mobile measurements due to browser/environment issues.

## Chrome Remote Debugging Failure
**Symptoms:** `browser_exec` fails with `ModuleNotFoundError: No module named 'cdp_use'` or `DevToolsActivePort` file missing.

**Permanent Fix (Windows):** `cdp_use` must be installed into Hermes' internal Python 3.14 environment, not the system Python. The two environments are separate — installing via `pip install cdp-use` installs into the system Python and does nothing for the browser tool.

```python
import subprocess
# Find Hermes Python path
result = subprocess.run(['python', '-c', 'import sys; print(sys.executable)'], capture_output=True, text=True)
print(result.stdout)  # Will show Hermes Python 3.14 path

# Install into the correct environment
hermes_python = r'C:\Program Files\WindowsApps\NousResearchInc.HermesAgent_<version>_x64__<id>\app\resources\agent-payload\tools\python-3.14.9+<date>-win32-x64\python.exe'
subprocess.run([hermes_python, '-m', 'pip', 'install', 'cdp-use'], capture_output=True, text=True)

# Verify
subprocess.run([hermes_python, '-c', 'import cdp_use; print("OK")'], capture_output=True, text=True)
```
Note: The Hermes Python path includes the app version; find it by checking `execute_code` `sys.executable` output. The `cdp-use` pip package already satisfies all dependencies as a pure-Python wheel.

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
