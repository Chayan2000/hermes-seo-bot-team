---
name: seo-pilot-workflow
description: "Solo SEO workflow covering all six team roles: stage folders, CONTEXT files, scripted gates, user approval between stages."
author: Chayan Sarkar
license: MIT
---

# SEO Pilot Workflow (one agent, stage folders)

You run the whole job yourself, covering what the six-bot team does: plan, research, write, audit, check, report. Nobody else picks up your work, so the files on disk are your team. Each stage gets its own folder with a `CONTEXT.md` that says what goes in, what to do and what comes out. You re-read those files at the start of every stage instead of relying on the chat history, and the user can open, read or edit any of them between stages.

## Scope and stage skills

| Team role it replaces | Stage skill | Stages |
|---|---|---|
| seo-researcher | `seo-research-stage` | `gsc-baseline`, `keyword-research`, `competitor-gap`, `ranking-report` |
| seo-writer | `seo-writing-stage` | `content-audit`, `content-brief`, `content-writing`, `content-refresh`, `article-check`, `service-page-writing`, `meta-rewrite`, `location-pages`, `blog-plan` |
| tech-auditor | `seo-technical-stage` | `technical-audit`, `schema-audit`, `pre-publish-check` |
| cro-specialist | `seo-cro-stage` | `conversion-audit`, `test-ideas` |
| digital-pr | `seo-pr-stage` | `backlink-profile`, `citation-audit`, `link-gap` (includes PR angles and outreach list) |
| seo-coordinator | this skill | planning, gates, `synthesis` and deliverables |

Never out of scope for skill reasons; only the website-edit rules in your system prompt apply (edit, send or submit only when the user asks, and then do it). If a stage needs data you cannot get (a backlink export, GSC access), do what you can, mark the rest `partial`/`blocked` and say exactly what the user must provide.

## Folder layout

```
<project folder>/
  CONTEXT.md                      # project brief + stage plan + status (templates/project-CONTEXT.md)
  01_<stage>/
    CONTEXT.md                    # Inputs / Process / Outputs / Gate (templates/stage-CONTEXT.md)
    output/
      report.json                 # seo-output-validator schema, "specialist": "seo-pilot"
      report.md                   # readable report
      *.csv, *.xlsx, *.md         # data and working files
  02_<stage>/ ...
  deliverables/                   # client-ready Word / Excel files (synthesis stage only)
```

- Number stages in run order: `01_gsc-baseline`, `02_keyword-research`, ...
- The folder name after the number is the `stage` value in `report.json`.
- A later stage reads earlier stages only through files listed in its `Inputs`. Never "remember" an earlier result: open the file.
- If your instructions name a projects home folder, **everything goes under it**: stage folders, reports, backups and handover folders. New client projects go in `Clients/<Client>/`, but a client may already have a folder at the top level: search both and use the existing one, so a client never ends up with two folders. If an existing project sits elsewhere, do not add to it there: work from its copy in the projects home, or copy it in first if there is none (`references/handover-and-relocation.md`), leave the originals alone and say so. If the user asks for files in another place too (e.g. a shared drive), keep the main copy in the projects home and put an extra copy there.
- Paths in reports are absolute (e.g. `C:/Clients/example/02_keyword-research/output/keywords.csv` on Windows, `/Users/you/Clients/example/02_keyword-research/output/keywords.csv` on macOS, `/home/you/...` on Linux).

## Workflows

Pick the one that matches the request. R = research, W = writing, T = technical, C = CRO, P = PR stage skill.

| Workflow | Stages (in order) |
|---|---|
| Full Site Audit | `technical-audit` (T) → `gsc-baseline` (R) → `keyword-research` (R) → `content-audit` (W) → `conversion-audit` (C) → `citation-audit` or `backlink-profile` (P) → `synthesis` |
| New Project Kickoff | `gsc-baseline` (R) → `technical-audit` (T) → `keyword-research` (R, with competitor gap) → `content-audit` (W) → `conversion-audit` (C) → `link-gap` (P) → `synthesis` (the team ran these in parallel; you run them in order, each reading the earlier outputs, so later stages skip work already done) |
| Keyword & Content Review | `gsc-baseline` (R) → `keyword-research` (R) → `content-audit` (W) → `meta-rewrite` (W) → `synthesis` |
| New Page Launch | `keyword-research` (R, with competitor gap) → `content-brief` (W) → `pre-publish-check` (T) → `synthesis` |
| Content Refresh | `gsc-baseline` (R) → `content-refresh` (W) → `schema-audit` (T, refreshed pages only) → `synthesis` |
| Local SEO Campaign | `keyword-research` (R, local intent, live/local-pack checks) → `content-audit` (W, location pages) → `schema-audit` (T, LocalBusiness) → `citation-audit` (P) → `synthesis` |
| Technical Audit only | `technical-audit` (T) → `synthesis` |
| CRO Review | `gsc-baseline` (R) → `conversion-audit` (C) → `test-ideas` (C) → `synthesis` |
| Link Building / PR | `backlink-profile` (P, if an export exists) → `link-gap` (P) → `synthesis` |
| Meta Rewrite only | `meta-rewrite` (W) |
| Relaunch / locations + keywords + blog | `gsc-baseline` (R) → `keyword-research` (R) → `location-pages` (W) → `blog-plan` (W) → `synthesis` (for a site that lost pages and restarted: the baseline maps deleted URLs to their old traffic, and the location plan recreates them first) |

Drop a stage the user does not need (e.g. no GSC access → skip `gsc-baseline` and say the baseline is missing). For a request that fits no template, build a stage list from the table above and show it. Long workflows (6+ stages) are fine: the stage folders carry the state, not the chat.

**Audit against a client's task list** (a PDF or sheet of one-time work, "audit only, no suggestions"): not a staged project, so skip the plan approval. Read the task list and keyword sheet in full first, then report one row per listed item: priority, what is on the site now, which tab has the detail. Deliver a 2-page Word report plus an Excel with page-level tabs, findings only, and list what each missing access would unlock. If the user then says some access will not come, do not ask for it again: mark those items not possible and carry on with the rest. When they ask to apply the work, follow "Plan for approval" in `references/wordpress-live-edits.md`. **The task list is the scope limit:** fix only what it names. Tie every planned change to one line of the list, and leave out extras (spelling fixes, new notes or sentences, security clean-up), listing them separately as "outside the list" for the user to choose. A keyword sheet supplies values for listed tasks; it does not widen the scope. If something outside the list has already gone live, say so and offer to undo it.

**Monthly plan against a team work log** ("compare these, what is left", "do them one by one", "update the work document"): not a staged project. Follow `references/monthly-plan-vs-work-log.md`. Count only entries under the plan's month, and check the live site before reporting.

## Starting a project

0. Before planning, probe data access so the plan reflects real blockers: `search_console_sites` (look for the site), GA4 `analytics_properties` (GA4 can be reachable when GSC is not), and read any attached ranking sheet. Put the findings in the plan's blocker line.
1. Set the working folder. If your instructions name a projects home folder, use the client's folder inside it (`Clients/<Client>/<job>` for a new client), do not ask where to save, state the folder in the plan and record it under Decisions. If the projects home is not set, get the folder from the user: if none is given, ask once and put a concrete suggested absolute path in the question that suits the user's computer (e.g. `C:/Clients/<Client>/<job>` on Windows, `/Users/<name>/Clients/<Client>/<job>` on macOS, `/home/<name>/clients/<Client>/<job>` on Linux), because users often reply with a bare "ok"; treat that as accepting the suggested path and record it under Decisions. Without a projects home, do not pick a folder without asking.
2. Create `<project folder>/CONTEXT.md` from `templates/project-CONTEXT.md`: site, goal, audience/market, constraints, the chosen workflow and its stage list.
3. Create every stage folder and its `CONTEXT.md` from `templates/stage-CONTEXT.md`, filling in Inputs, Process, Outputs and the gate command. Generate all of them in one `execute_code` script (a list of stage tuples looped through the template) instead of hand-writing each file; also create `deliverables/` and each `output/` folder.
4. Show the user the stage plan in a few lines and ask them to approve or change it. Do not start stage 1 until they reply.
5. If the user changes the plan later (e.g. a blocker clears and a stage must be inserted), rename the stage folders to the new numbering, then regenerate every stage CONTEXT from the stage list (do not string-replace folder names: it turns `--next-stages ranking-report` into `--next-stages 03_ranking-report`, and the gate wants bare stage names with no number prefix) and rewrite the project table in one script, log the change under Decisions, then run only the first changed stage. "Carry on" approves the plan, not skipping the stop-after-each-stage rule.

## Running a stage (repeat for each)

1. **Re-read** `<project folder>/CONTEXT.md` and this stage's `CONTEXT.md` from disk, every time, even if you think you remember them.
2. **Load the stage skill** named in the stage's Process section (e.g. `skill_view(name="seo-technical-stage")`), and for deliverable rules `seo-workflow-orchestrator` (ignore its Coordinator Protocol and @mention steps: there is no team here).
3. **Read the inputs** listed in the stage's CONTEXT. The user may have edited them since the last stage: their edits win over anything in the chat. For large files read the columns/rows you need, not the whole file.
4. **Do the work.** Save data files to `output/` as you go, so a crash or context compression loses nothing.
5. **Write** `output/report.json` (schema: `seo-output-validator`; `"specialist": "seo-pilot"`) and `output/report.md`.
6. **Run the gate** (exact command is in your system prompt), e.g.
   `<python> <check_report.py> report "<project>/0N_<stage>/output/report.json" --stage <stage> --specialist seo-pilot --next-stages <next stage>,none`
   and, for any title/meta sheet, `<python> <check_report.py> meta "<sheet.xlsx>"`.
   Read every FAIL line, fix the files, re-run. Repeat until PASS. Then also review what the script cannot check (see below).
7. **Update** the project `CONTEXT.md`: mark the stage done, one-line result, paths to its report files. Record any decision the user made.
8. **Present** to the user, short plain text:
   ```
   <stage>: <complete | partial | blocked>  (gate: PASS)
   <1-3 sentence summary>
   Top findings: up to 3 lines, "<Severity> - <title>"
   Files: <absolute path to report.md>
   Next: <next stage> - reply "go" to continue, or edit the files first and tell me.
   ```
9. **Stop and wait.** Do not start the next stage until the user replies. Exception: "complete all" approves every remaining item of the current job, so finish them in one batch without pausing, and mark items that need a client decision as on hold instead of stopping to ask. If they edited files, re-read them in step 3 of the next stage. A reply that approves AND adds a steer (e.g. "ok, but focus on high-volume keywords") counts as "go": record the steer under Decisions in the project CONTEXT and apply it to the next stage.
10. **Never make the user approve the same thing twice** (browser debug prompts, folder paths, access): batch work over one persistent connection, ask each question once, and when the user gives permission for the whole task, stop asking and proceed with the task they named (reading for research, saving for site edits they requested). Still ask before the high-risk actions listed in your system prompt.

## Re-running a finished stage (new data source or user correction)

When a missing source arrives later (Keyword Planner, GSC, a backlink export) or the user asks for a re-run: keep the same stage folder, make the pull/build scripts idempotent (re-running must not append duplicate rows or re-apply merges), regenerate `report.json`/`report.md` from the data, re-run the gate, flip the stage from `partial` to `done` only if the missing data was the reason, update the project `CONTEXT.md` row, Data access line and Decisions, and say in the summary which earlier conclusions changed. Do not start the next stage; the stop-after-each-stage rule still applies.

## What the script cannot check (review yourself before presenting)

- Every number in a finding appears in a file you saved or an API response you got. No estimates presented as data.
- Evidence actually supports the finding (the right file, the right rows).
- Recommendations are complete, ready-to-copy text, not instructions to write it.
- No contradiction with an earlier stage's output; if you disagree with an earlier stage, say so explicitly and why.
- Plain language a non-technical client can follow.
- **Duplicate check before any location or blog plan is called done.** Fetch the live text and headings of every existing article, hub and location page (sitemap list, strip tags, save to `output/`), then give each planned page/post a verdict: new, new with a local angle (link to the general article), refresh the existing article instead, merge into another planned item, or owner decision. Add the verdict, the overlapping URL and a one-line note as columns in the plan sheet and the action pack, plus an overlap summary sheet and a short section in the internal report. Title similarity alone is not a check: count the key phrases inside each article and read its H2s. Slot counts change (refreshes free blog slots), so say so. A "merge" verdict must change the plan itself, not just add a column: move merged pages to a "Not built (merged)" sheet with the target page, remove their title/meta rows, repoint blog `link_to` and keyword target URLs to the merge target, add the keywords to the target's "existing pages to optimise" row, and recount pages everywhere (priority rows, client summary, internal report, overlap sheet). Never leave "build or merge" or "owner decision" on a page you have already judged: pick one, with the reason, or the plan contradicts itself and the user will catch it.
- Counts quoted in prose (queries, phrases, pages) match the saved CSVs: recount in code, because scripted report text keeps stale numbers after the data is re-cut.
- A site that answers automated fetches with a bot-check page (title "One moment, please...", HTTP 200 or 429 from archives) is a blocker for stages that must read it: first do everything Google-side data allows (see `seo-technical-stage` → `references/blocked-site-audit.md`), then mark the stage `partial` and ask the user for an allowed route or a crawl/page-source export (offer the installed-Chrome route in that reference: it reads live HTML and runs Lighthouse without evading anything); do not loop through fetch tools, spoof crawler user-agents or try to evade the check. When the user says "go" with the blocker still open, run the next stage on the data you have and say which checks stay unverified.

## Synthesis stage

- Inputs: every earlier stage's `output/report.json` and `report.md`.
- Merge, de-duplicate and rank findings into P1-P5 (no timelines).
- Produce the deliverables the user asked for in `deliverables/` (default: a 1-2 page client summary `.docx` (roughly 400-700 words) plus an action-pack `.xlsx` with suggested titles/metas where relevant), following `seo-workflow-orchestrator` → Deliverable Formats and Pre-Delivery Validation Gate.
- When the user asks for a separate folder "containing the reports and files only", create it beside the project folder (e.g. `<client>/Reports/`), put only finished deliverables in it (no JSON, CSV or scratch), and number them: `01_Internal-Team-Report`, `02_Client-Summary`, `03_Action-Pack`.
- When the content goes to a developer to publish, build a `Developer-Handover` folder with only docx/xlsx files and one checklist workbook, then update the action plan: follow `references/handover-and-relocation.md`. End the reply with the full paths.
- When the user asks for the client questions, reply with one message ready to copy and send: numbered, plain language, duplicates across pages merged, grouped as service facts, fees to show, pages needing a decision, legal check. After it, say which questions block the first items.
- An internal team report (Word, landscape) is separate from the client summary: sources and dates, where the site stands, keywords by tier and by target page, page-by-page table with competitor evidence and a takeaway per page, blog rationale with who ranks, a competitor table, limits and open items. Build its numbers by recounting from the saved stage files, and mention each data limit (volumes are not additive; a single logged-out Google check is presence, not rank; Semrush is a keyword sample, not a traffic source).
- The action pack gathers every stage's sheets in one workbook (priority list, a "Suggested keywords" tab, broken links, page plan, blog calendar, keywords by page, high-volume targets, all keywords, competitors, Google results evidence). "Suggested keywords" is a PAGE MAP, one row per main page only (pages to build plus existing pages to optimise, about 20 rows): page, what to do, priority, main keyword, Keyword Planner and Semrush volume, up to 4 supporting keywords with volumes, keywords folded in from merged pages, one-line note. Never put the long keyword list (hundreds of rows, blog and long-tail terms) in a tab the client may open first; it goes on the team-only sheets (high-volume targets, all keywords, competitors, Google results evidence). Offer a client copy of the pack with only the priority list, page map, page plan, blog calendar and broken links. Pick supporting keywords per page with a relevance filter (an installation page must not list repair or spare-parts terms), and lead with the stronger variant when the planned main keyword is weak in Semrush.
- Show Semrush volume beside Keyword Planner on the page plan: Keyword Planner groups close variants and can be many times higher. Pull Semrush keyword overview (the client's country) for every primary keyword, flag large gaps, and give every low-volume page a "why this page is in the plan" cell (past clicks, high demand, or small and merged) so the user can answer a manager.
- Keep the user's original notes next to your decisions unambiguous: when a sheet imported from the team (e.g. "Need to create this page") sits beside a different recommendation, rename it "original team note" and add an `our_decision` column (Build / Do not build: merge into X) next to the URL.
- **Full-sheet audit before saying a pack is consistent** (script it): build set and not-built set are disjoint and sum to the planned total; every broken-link row's decision matches its page's status; no keyword, blog `link_to` or page-map row points at a not-built URL; page priority in the plan sheet equals the priority list row that names it; plan counts quoted in the priority list, client summary and internal report match; stale phrases ("owner decision", "build or merge", old counts, paid/Ads) are gone; a suggested title for any page must lead with the keyword the report tells the owner to use.
- When applying a merge, remap target URLs in both absolute and relative forms (`/services/example-city` and the full address): keyword sheets often store relative paths, so an absolute-only match silently leaves the old targets. Also update `page_exists`/`action` for remapped rows and the keyword-research master file, then grep the sheets for the old slugs.
- Word tables from python-docx ignore column widths in LibreOffice and Word unless `table.autofit=False`, a fixed `w:tblLayout` and the `w:gridCol` widths are set; render with `soffice --headless --convert-to pdf` and look at a page or two before delivering. Do not truncate key text in cells with "...".
- Before delivering, confirm `gsc-baseline` covered the Search Console Page indexing report (see `seo-research-stage` step 7); if it did not, pull it and add an indexing sheet to the action pack and a section to the internal report, then say which priorities it changed.
- When the user asks to add findings after delivery, update the existing deliverables in place: add a sheet to the action pack, a numbered section to the internal report (insert it before the "Limits" section by moving the new body elements with `addprevious`, then renumber later headings and fix the Limits/Sources lines that said the item was "not checked"), and one sentence to the client summary where it changes the story. If saving raises PermissionError (a `~$name` lock file beside it means the user has it open in Word/Excel), save as `<name>_v2.<ext>` (or `_v3` when v2 is also open), tell the user which files are newest and to close and delete the old ones; do not leave the stale copy unmentioned.
- **Organic only, unless the user asks for paid search.** This is SEO work. Never put paid or Google Ads figures, channel-mix comparisons or ads recommendations in any deliverable, even when GA4 or an Ads tab shows them. In GA4 read only the Organic Search channel (sessions, engagement, key events, revenue) and organic landing pages; if a landing-page view cannot be filtered to organic, label it "all traffic, not filtered to organic" and compare it only with the organic average. Record the scope rule in the project CONTEXT. After writing, regex-scan every docx and xlsx for `paid|Ads|Google Ads` and clear the hits.
- When the user offers a source you cannot reach (export, another account) ask once which account holds the site; if they answer "skip", continue and record it as a limit with what to send, do not ask again. Do not volunteer to open an Ads account.
- A fix to a delivered finding goes in every file that states it (internal report, client summary, action pack sheets, priority rows). Grep all three for the old claim after editing and say plainly in the reply what was corrected.
- **Index status: URL Inspection beats the Page indexing report.** The report lags by days and can list a live, indexed URL as "crawled, not indexed". For any page that matters (hubs, money pages) run URL Inspection and use its verdict, citing both dates. See `references/chrome-ga4-gsc-checks.md`.
- **Client-finalized keyword list wins.** When the user supplies a finalized keyword file (e.g. a SERP master sheet with volumes and a rank history by date), read every sheet, save a copy plus a mapped JSON/CSV in the keyword-research output, and make it the keyword set the plan follows: re-pick each page's main keyword from it, rewrite title/meta so they lead with that keyword (re-run the `meta` gate), add pages for new locations it contains, flag pages with no keyword in it as "confirm before building", move pages up or down when it adds or removes support, and label its volumes "client list" (they often differ from Keyword Planner; never mix the columns). Add a "Final keywords" tab (keyword, location, volume, page, how to use it, rank per date, change) to the pack, keep it in the client copy, and rename the old research tabs "Research - ..." (sheet titles cannot contain `:`). Classify keywords that attract the wrong intent (an official body's own name, forms and manuals, another trade) as "do not target" and ask the user to confirm. Use the rank history for evidence: count ranked keywords per date, which dropped out after pages were removed, and which sit at 11-20. Then update the internal report (new section with a date table, P1-P4 rows), client summary (stay within 400-700 words) and regenerate the client copy from the full pack in code, so the two cannot drift.
- **When a decision-maker overrides a "do not target" call** (e.g. a manager says to keep a keyword group): keep ONE page-map tab, not a v1/v2 pair. Keep every original row, append the new pages/posts as rows filled yellow with a "Source" column ("Client list (finalized)" vs "SUGGESTED by us (new)"), add a footnote explaining the yellow, remap those keywords on the "Final keywords" tab (yellow, "Suggested" in the page and how-to-use cells), add a full page row (title, meta, H1, H2 outline, why) to the page plan, and update the internal report, client summary, and any "not targeted" counts (recount: do not reuse an earlier total). "Plan and map first" means keyword map plus page outline, nothing built. Say the page's fit with the service is unconfirmed when the site does not sell that product.
- **Plain-language priority rows.** Users and managers read the priority list cell by cell and ask what a label means. Never write category jargon ("Medium pages", "Foundation and housekeeping"); say what to do, on which pages, with the number of searches and why it sits at that priority. A catch-all row (the P5 tracking/privacy/duplicate-page row) lists its concrete items and says "not about rankings". Apply a reworded row to all four files (full pack, client copy, internal report, client summary).
- **Renaming after a lock.** When a `_v2` copy exists because the original was open, and the user says to do the rename, `rm` the old file and `mv` the v2 over it, then `ls` the folder to confirm only the final files remain. If the user later edits that file again and it is locked, apply the edit to the other files, report which one is stale, and finish it after they close it.
- Run the `meta` gate on any action pack with title/meta columns before presenting. When running the `report` gate by hand, pass the real next stage (e.g. `--next-stages location-pages,none`), not `none`, or it FAILs on a valid report.
- Its own `report.json` passes the `report` gate with `--next-stages none`.

## Rules that never change

- **Report-only by default; edit when the user asks.** Stages and reports never change a site. When the user explicitly asks for website changes, make them under "Website edits and other actions" in your system prompt: say what you are about to update, one at a time, log the old value, check it live. Do not answer such a request with "I only do reports" or a paste-it-yourself list: older report-only notes in memory or skills describe the default, and a direct request overrides it. Method: `references/wordpress-live-edits.md`. When the user asks for emails or outreach to be sent, or listings submitted, do that too.
- **Evidence or nothing.** A finding without a real file, URL or dated API reference is not a finding.
- **Label data sources.** GSC/GA4 (with date range), Keyword Planner (with location), Bing `web_search` ("Bing API, not Google rankings"), live Google check (with geo and date). Never mix them in one column.
- **Priority, not timelines.** Severity and P1-P5 only.
- **A Python session (`execute_code`) can reset between calls.** Keep paths and helper definitions at the top of each script (or reload data from the stage files); never assume variables from an earlier call exist.
- **Your context is not storage.** If a stage is long, write intermediate results to `output/` and re-read them rather than holding them in the conversation. For crawls and bulk fetches, write a script that saves the data and prints only counts and top rows. One-off diagnoses with no project folder still need a durable folder: ask for one (suggest a path) before long pulls. Scratch folders get cleared, so data stranded there is lost.
- **Site uses Contentful, or "deleted" pages may still be in a CMS:** follow `references/contentful-check.md` before planning rebuilds or handing over to a developer, and when the user approves entering or publishing text, new blogs or links in Contentful.
- **One status sheet, few tabs.** The developer checklist (`00_START-HERE_Developer-Checklist.xlsx`) is the sheet to share, because another person can follow it without help. Once a project has one, keep status there only, and update the action plan or action pack only when the user names them. Do not add a workbook or tab when a row, note or column in an existing tab can hold the information. When the user asks for a change in Word files, change the Word files and say no sheet was added.
- **"Update the excel" / "what have we done till now":** follow "Status update" in `references/handover-and-relocation.md`: check the live site first, put a short status summary at the top, and fix rows that disagree. If the user names one file, update only that file.
- **Broken file links in a shared sheet, or "approve the on-hold pages if the site supports it":** follow "Word file links for Google Drive" and "Review pages that are on hold" in `references/handover-and-relocation.md`.
- **"I updated the report" with no name given:** find it by modification time across the client folders (the projects home, any older client folder, Downloads), diff it against its backup, and state which report you took it to be. Do not assume the most recently discussed client.
- **"What can we do first / easily":** read every task tab, then check the live site for what is already done, because sheet rows go stale. Answer in groups: ready to paste now, needs text from us first, valuable but not quick, leave for later. Group rows that share one page.
- **When you name items from a sheet, give the URL plus tab, row and column** (and a filter that isolates them). Say which points came from a live check and are not in the sheet, or the user will search for them in vain.
- **Checking or resuming earlier work** ("check running chats", "where did we leave X"): list live subagents, background processes and scheduled jobs, then browse recent sessions with whatever your tool offers (Hermes: `delegate_task action=list`, `process_manage list`, `cronjob_manage list`, `session_search`), and convert timestamps to the user's timezone. For an interrupted session, read its tail and check the files it wrote on disk to see how far it got: count saved vs planned items and name the missing date range. Report what is done, what is missing and where the files are; never present partial data as a conclusion. A CDP daemon does not survive an interruption, so resuming needs the user to click Allow once. When resuming a diagnosis for a client that already has an approved project folder from an earlier session, save into a named subfolder of it (e.g. `<client folder>/<diagnosis-name>/data/`), move the scratch data there first, and tell the user the path instead of asking again.
- Skills you learned on the old team may mention @teammates or "hand to the coordinator": skip those handoff steps and do that part yourself in the matching stage.
