# Sample report: boostitjunior.in

A real seo-pilot audit of [boostitjunior.in](https://boostitjunior.in/), the site of this repo's author, run in Claude Code on 22 December 2026. It uses **public data only**: no Search Console or GA4. The audit did not change the site.

**The files a client would get:** [client summary (Word)](client-summary.docx) and [action list (Excel)](action-list.xlsx)

## Summary

The site is technically sound: all 76 pages in the sitemap load correctly, can be indexed and have unique titles. The biggest opportunities are in content and trust. Eighteen city pages are short and share much of their wording, and visitors see little proof of results. This was a public-data audit, so it doesn't show which pages bring clicks or enquiries.

## Findings

| Priority | Severity | Finding | Example |
|---|---|---|---|
| P1 | High | 18 city pages are short and share much of their wording | [page](https://boostitjunior.in/seo-company-in-ranchi/) |
| P1 | High | No case studies, and the strongest result is hard to find | [page](https://boostitjunior.in/seo-expert-kolkata/) |
| P2 | Medium | The best offer appears on one page only | [page](https://boostitjunior.in/seo-expert-kolkata/) |
| P2 | Medium | The chat box covers page content on small screens | [page](https://boostitjunior.in/contact/) |
| P3 | Low | The site calls itself both an agency and a one-person studio | [page](https://boostitjunior.in/contact/) |
| P3 | Low | 17 key pages can use their search snippet space better | [page](https://boostitjunior.in/services/) |
| P3 | Low | Breadcrumb data skips a level on 20 pages | [page](https://boostitjunior.in/seo-company-in-ranchi/) |
| P3 | Low | The contact form requires a last name | [page](https://boostitjunior.in/contact/) |
| P4 | Low | Some pages are slow on the first visit | [page](https://boostitjunior.in/services/seo/small-business/) |
| P5 | Low | Basic security headers are missing | [page](https://boostitjunior.in/) |

## One finding in full

**18 city pages are short and share much of their wording**

Eighteen of the 19 city SEO pages (such as 'SEO Company in Ranchi') have 532 to 684 words, and 54% to 78% of each page's five-word phrases also appear on at least one other city page. The Kolkata page is different: 2,692 words and 1% shared. Google's spam policies warn against sets of similar pages made to rank for nearby searches. The pages are honest that there is no local office, which helps, but as a group they carry some risk and may struggle to rank. No penalty was seen or tested.

**What to change:** Decide page by page. Keep a city page only where you can add something true and specific, such as work done for a business there (with permission) or your own check of that city's search results. Fold the others into /services/seo/ with 301 redirects, under this heading and text: 'SEO across India, from Kolkata' / 'I work with businesses across India by video call and shared document. The studio is in Kolkata, and you deal with the person doing the work.' Check Search Console first and keep any page that already brings clicks or enquiries. Hold off on new city pages until this is settled.

## Already working

- All 76 sitemap pages load correctly, can be indexed and have the right canonical tag.
- No broken internal links were found among the 78 internal addresses linked from those pages.
- Every page has one H1 and a unique title and meta description.
- No invalid structured data code was found on any page.
- Phone, email and WhatsApp links are on every page.
- The About page names the founder and explains how the work is done.

## What this report does not cover

- Public data only. Search Console and GA4 were left out by choice, so this report says nothing about clicks, rankings, enquiries or which pages earn traffic.
- Core Web Vitals were not measured because Google's PageSpeed service had reached its daily limit.
- Backlinks, business listings and external links were not checked.
- Phone layout was checked with automated screenshots 500 pixels wide, not on a real phone.
- The checks are from 22 December 2026. The site may have changed since.

## How it was made

The audit ran four stages: technical, content, conversion and synthesis. Each stage report, and the title and meta sheet, passed `check_report.py`, which checks format, evidence references and text lengths. It does not prove that a finding is right. Normally seo-pilot stops for approval after each stage; here the owner agreed the scope up front and the stages ran back to back.
