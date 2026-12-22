---
name: seo-cro-stage
description: "CRO stages: conversion paths, forms and CTAs, trust signals, UX audit, GA4 funnels and events, test ideas."
author: Chayan Sarkar
license: MIT
---

# SEO CRO Stage

The method the team's cro-specialist used, written for one agent working in stage folders (`seo-pilot-workflow`). The goal is more enquiries or sales from the organic traffic the site already gets. Every recommendation names the page, the element, and the exact change (button text, form fields to remove, the trust block to add and where).

## Inputs to use

- Top organic landing pages from GSC / GA4 (an earlier `gsc-baseline` stage, or pull them now).
- GA4 (google_search_analytics MCP `analytics_report`): sessions, engagement rate and key events per landing page, device split, and the `eventName` list.
- The live pages (fetch HTML; use `browser_exec` with the user's Chrome for screenshots, mobile viewport and anything JavaScript-rendered).

## conversion-audit

1. **Measurement first.** List the key events that exist in GA4 and the ones missing (form_submit / generate_lead / phone_click / email_click / purchase / begin_checkout). If none exist, that is finding 1 (P5 foundation): conversion rates cannot be reported, so say so instead of estimating.
2. **Pick pages**: the top 10 organic landing pages by sessions plus every page whose job is to convert (contact, quote, booking, checkout, key service pages).
3. **Per page, record** (save `cro-pages.csv`): primary CTA text and position (above the fold on mobile?), number of competing CTAs, phone number clickable, form length (field count, required fields), trust signals present (reviews with source, accreditations, guarantees, case studies, real photos, address/NAP), page speed signal from any technical stage, message match between the ranking query and the headline.
4. **Funnel** (when GA4 events allow): landing → engaged → CTA click → form start → submit. Report the step with the largest drop, with numbers and date range.
5. **Device**: compare mobile vs desktop engagement and conversions; mobile layout problems from screenshots.
6. **Findings**: one per real problem, with the screenshot or file row as evidence, "why this matters" in plain language, and the exact change.

## test-ideas

Up to 10 ideas, saved as `cro-test-ideas.csv`:
`page | hypothesis ("Because <evidence>, changing <element> to <exact change> will increase <metric>") | metric | priority (P1-P5) | effort | evidence path`.
Rank by expected impact on organic conversions × confidence of the evidence ÷ effort. No timelines, no promised uplift percentages.

## Rules

- No invented benchmarks ("average conversion rate is 3%") unless cited with source and date; prefer the site's own numbers.
- Never recommend fake urgency, fake reviews or hidden fees.
- Copy changes are final text, ready to paste.
- This stage only recommends changes. Edit the site only when the user explicitly asks, under "Website edits and other actions" in your system prompt.
