# Monthly strategy vs team work log: what is left, then deliver it

Use when the user sends the month's client strategy (PDF) and a running work document (docx) and asks what is left, or asks to work through the gaps. No stage folders or report gate are needed for the comparison itself.

## Compare

1. Read both files to the last line. Work documents run to thousands of lines and file-reading tools cut long files short, and the newest month is at the end.
2. Split the log by its date headings (`JULY`, `Date: ...`, `<Month> Work Start`) and count only entries under the plan's month. Earlier months repeat the same task names (backlinks, alt text, GBP), so counting the whole file marks open work as done.
3. List every counted deliverable in the plan (workstream table plus approval notes), including the final checks and monthly report.
4. Look in the same folder for sibling drafts by client name and date (blog content, GBP post) before calling a task not started. Drafts are often kept outside the work document. Compare a draft's title with the title in the plan.
5. Check the live site, because logs miss work and logged work can be faulty:
   - Pages: status, title, meta, body copy present, canonical.
   - Schema: parse the JSON-LD and check every field the plan promises. Look for template placeholders in URLs and for missing `availability`.
   - WordPress: `/wp-json/wp/v2/posts`, `/product` and `/media` with `orderby=modified` show what was edited this month.
   - GBP work and backlinks cannot be confirmed from the site. Say "not logged", never "not done".
6. Check finished items against the plan's own wording (for example, the target city in every meta) and the title/meta length rules.

## Report

- One table: task, planned, done, left. Then faults in the finished work, then questions for the team member. Put the client approval that blocks the top item first.
- "What is left" means the plan's own tasks only: a short numbered list, one line each with its status. Leave out extras you found, optional improvements, open questions and the done list, because they bury the answer; offer them separately only if asked. Add one line for plan items you could not verify.
- When the user points to entries you did not count, re-read the file, then show which month each entry belongs to in a per-month table. Do not change the count to agree, and say plainly if the recheck found anything you missed.
- When the user narrows to a start date, confirm whether that was already the cut-off and list only what follows it.
- State which copy of the document was read and its saved time, since the team may be editing an online version.

## Deliver the gaps one by one

- "One by one" with named tasks means: produce those now as one implementation-ready Word document, then name the next group and wait.
- Save under the client's existing project folder in a month folder, numbered by task group: `<client folder>/<Month YYYY>/01_<tasks>/`, with supporting data in `data/`.
- Deliver the planned counts first. If the real gap is larger, save the full list and mention it as input for the next plan. When the user says "check whole site", check every sitemap URL and put the extra fixes in their own clearly labelled sections (planned / extra), so the team can finish the agreed scope and leave the rest.
- Re-count each issue on the live site before writing. The plan's number goes stale as new pages are published, and a duplicate fix must cover every page in the group.
- Before choosing pages, re-read the plan's section for that task: it may name the pages, set the wording (a "from" price, the target city) or exempt the task from approval, and a summary of it can be wrong.
- When the plan gives a count but not the pages ("5 pages"), choose them from Search Console data and visible faults, excluding every URL already in the work log (search its text and its hyperlinks), give the reason per page, and tell the user how they were chosen.
- Finished items that miss the plan's wording go in their own section of the same document as updates, not in the count of remaining pages. Flag pages already edited this month, so the team member's work is not overwritten.
- A multi-task on-page set is one Word file to work from, plus one Excel file with the same copy beside the current values, a "Done?" column and an all-pages result tab. Generate both from the same data so they cannot differ.
- Ask for the client's target keyword list before writing titles, metas and schema, or look for it in the ranking report, because adding it afterwards means rewriting delivered files. Add a keyword map (keyword, one main page, title, status) to both files.
- When the user then asks you to apply the document on the site, follow `references/wordpress-live-edits.md`.
- Titles, metas and dated report pages: `seo-writing-stage` -> meta-rewrite and `references/report-archive-metas.md`. Schema: `seo-technical-stage` -> Schema deliverable.
- Alt text and internal links: `seo-writing-stage` -> `references/alt-text-and-internal-links.md`.
- GBP services: `seo-pr-stage` -> `references/gbp-services.md`.
- After live edits, offer the before/after report and the work document update (next section), because the team tracks and reverts work from those two files.
- When the user drops a task or keeps it for themselves, remove it from every later "what is left" list and do not offer it again.
- Flag any added sentence, because plans often exempt links and metadata from client approval but not new copy.

## Update the work document ("update the SEO work document with these changes")

1. Check for the file's own `~$` lock file, then copy the original to the client's month folder in the projects home as the backup. Edit the original in place, so the team does not end up with two versions.
2. Read the last dated section with its run formatting, and see how earlier months logged each task type (heading wording, alt text table, source/link pairs). Copy that style.
3. Append a new dated section at the end. Leave earlier entries as they are, even where today's work replaced them; label the new entry as an update and name the date of the first version, because the log is a history.
4. Fill it from the change log or the verified report data, not from chat: heading with count, page URL, new values; for a fix, what was fixed; for a link, source, anchor and target.
5. Log only what was done. Copy written but unpublished is labelled that way. Do not add indexing requests, screenshots or tests that did not happen, even when earlier sections contain them; tell the user they are missing and offer the indexing requests.
6. Save to a temporary file and assert that every earlier text block and every embedded image is unchanged before replacing the original. Render the new pages and look at them.
7. In the reply give both paths, say that a pending list (if added) should be removed from a client copy, and mention that an online version needs the same update.
