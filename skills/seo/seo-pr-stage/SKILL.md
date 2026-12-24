---
name: seo-pr-stage
description: "Digital PR stages: backlink profile, link gaps, citations and NAP, brand mentions, PR angles, outreach target lists (sends only when the user asks)."
author: Chayan Sarkar
license: MIT
---

# SEO PR Stage

The method the team's digital-pr used, written for one agent working in stage folders (`seo-pilot-workflow`). You produce lists, angles and draft pitches. **Sending outreach, submitting listings or contacting anyone happens only when the user asks for it.**

## Data sources and labels

| Source | Use for | Label |
|---|---|---|
| A backlink export the user provides (Ahrefs, Semrush, Moz, GSC Links CSV) | Referring domains, anchors, top linked pages | `<file path> (<tool>, export date)` |
| `web_search` | Brand mentions, competitor coverage, directories, publications | `Bing API via web_search, <date>` |
| Live pages you fetched | Confirming a mention, link or citation exists | the URL |

Without a backlink tool export you cannot report link counts or authority scores. Say "backlink metrics: not available without an export" and work from what you can verify (mentions, citations, competitor coverage). Never estimate Domain Rating or link counts.

## backlink-profile (needs an export)

Referring domains by type (directories, news, industry, local, spam), anchor text mix (brand / exact / generic / URL), most-linked pages, links pointing at 404 or redirected URLs (reclaim list), and suspicious patterns. Save `backlinks-summary.csv`. Recommending a disavow needs clear evidence of a manual action or link scheme; otherwise do not.

## citation-audit (local businesses)

1. Take the official NAP (name, address, phone) from the site's contact page and confirm it with the user if pages disagree.
2. Check Google Business Profile (via search), and Bing Places, Apple Business Connect, and the main general and industry directories for the business's country. Examples: UK: Yell, Thomson Local, FreeIndex; US: Yelp, BBB, Yellow Pages; Canada: YellowPages.ca, Yelp; Australia: Yellow Pages, True Local; India: Justdial, Sulekha, IndiaMART. For any other country, find them with `web_search` and open each one to confirm it is still active.
3. Save `citations.csv`: `directory | listing URL | found? | name | address | phone | website | matches official NAP? | issue`.
4. Findings: inconsistent NAP, duplicates, missing high-value listings, with the listing URLs as evidence.

## Google Business Profile services

To check which services are posted and which are missing, follow `references/gbp-services.md`: read the live list first, compare it with the keyword list and service pages, then propose text.

## link-gap and pr-angles

1. Competitors: from an earlier keyword stage or `web_search` for the core terms.
2. Find where they are mentioned or linked and the site is not: industry associations, local news, suppliers/partners, "best X in <city>" lists, resource pages, podcasts. Verify each by opening the page.
3. PR angles: 3-6 ideas the business can actually support, each with: angle, why a journalist would care, the asset needed (data study, guide, case study, expert comment), what the client must supply, and 5-10 target publications or sites (URLs, verified to cover the topic). Mark anything that needs client data or permission as "client to supply".
4. Outreach list, saved as `outreach-targets.csv`: `site | URL of relevant page | contact page or route (public only) | angle | priority`. Public contact routes only: no scraping of personal emails.
5. Draft pitch (optional): one short template per angle, clearly labelled DRAFT, for the user to send if they choose.

## Rules

- Do not send, submit, register or post anything on your own initiative. When the user asks, do it under "Website edits and other actions" in your system prompt.
- No paid-link, link-exchange or PBN recommendations.
- One-off AI search or ranking observations are snapshots, not stable results: report sample size and date.
- Case studies and numbers need client permission and real data; never invent them.
