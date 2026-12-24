# Google Business Profile services: find what is missing

Use when the user asks to check or add services on a client's profile. Read and compare first, then propose; add only after the user has picked the services.

## Read the current list

1. Connect through the running Chrome daemon (`seo-pilot-workflow` -> `scripts/cdp_daemon.py`). Find the Google Search tab for the business in the profile the user named, and confirm the signed-in account and the "Your business on Google" panel.
2. The services editor is an iframe on that page (`/local/business/<id>/editprofile/services`), opened with "Edit services". It shares the page's origin, so read `iframe.contentDocument.body.innerText`: category, service name, full description. The visible rows cut descriptions short; the text does not.
3. Note the primary and additional categories, since services sit under one of them.

## Compare

1. Match the list against the client's keyword list and the website's service pages by meaning, not exact name ("Boiler Installation and Repair" covers "Boiler Repair").
2. Sort the gaps: no service at all, or partly covered by an existing one ("Emergency Plumber" beside "Plumbing"). Recommend the clear gaps first, up to the number in the monthly plan.
3. The list shows no dates, so it cannot tell you whether the month's services were already added. Ask the user or team member before adding more.

## Propose

- Write name and description for each gap from the live service page only. Keep descriptions under 300 characters, count them in code, and match the style of the existing entries.
- Reply with what is already posted (one line), a table of missing services with ready text and length, your recommendation, and which category they go under. Say that nothing was changed.
- Stay inside the split the user sets: if they keep the posts, do not draft or offer them again.

## Add

Follow the same rules as a website edit: announce name and description, log to `change-log.csv`, add one, re-read the list to confirm it, then continue. Inspect the "Add more services" form and prove it on one service first.

- The add form takes only the name (120 characters). The description belongs to the service's own entry, so plan it as a second step.
- Confirm a save from the server, not the form: fetch the iframe's `src` with `cache: 'no-store'` and read each `li[data-item-id]` (name and full description). Do this before every retry too, so a service is never added twice.
- Measure description length from the parsed text, not the raw HTML, because entities such as `&amp;` inflate the count past 300.
- If Save leaves the form open, follow `seo-pilot-workflow` -> `references/wordpress-live-edits.md`, "When a save button appears to do nothing".
