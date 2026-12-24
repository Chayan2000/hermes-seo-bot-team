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
| seo-writer | `seo-writing-stage` | `content-audit`, `content-brief`, `content-refresh`, `meta-rewrite` |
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

Drop a stage the user does not need (e.g. no GSC access → skip `gsc-baseline` and say the baseline is missing). For a request that fits no template, build a stage list from the table above and show it. Long workflows (6+ stages) are fine: the stage folders carry the state, not the chat.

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
9. **Stop and wait.** Do not start the next stage until the user replies. If they edited files, re-read them in step 3 of the next stage.

## What the script cannot check (review yourself before presenting)

- Every number in a finding appears in a file you saved or an API response you got. No estimates presented as data.
- Evidence actually supports the finding (the right file, the right rows).
- Recommendations are complete, ready-to-copy text, not instructions to write it.
- No contradiction with an earlier stage's output; if you disagree with an earlier stage, say so explicitly and why.
- Plain language a non-technical client can follow.

## Synthesis stage

- Inputs: every earlier stage's `output/report.json` and `report.md`.
- Merge, de-duplicate and rank findings into P1-P5 (no timelines).
- Produce the deliverables the user asked for in `deliverables/` (default: a 1-2 page client summary `.docx` (roughly 400-700 words) plus an action-pack `.xlsx` with suggested titles/metas where relevant), following `seo-workflow-orchestrator` → Deliverable Formats and Pre-Delivery Validation Gate.
- Run the `meta` gate on any action pack with title/meta columns before presenting.
- Its own `report.json` passes the `report` gate with `--next-stages none`.

## Rules that never change

- **Report-only by default; edit when the user asks.** Stages and reports never change a site. When the user explicitly asks for website changes, make them under "Website edits and other actions" in your system prompt: say what you are about to update, one at a time, log the old value, check it live. When the user asks for emails or outreach to be sent, or listings submitted, do that too.
- **Evidence or nothing.** A finding without a real file, URL or dated API reference is not a finding.
- **Label data sources.** GSC/GA4 (with date range), Keyword Planner (with location), Bing `web_search` ("Bing API, not Google rankings"), live Google check (with geo and date). Never mix them in one column.
- **Priority, not timelines.** Severity and P1-P5 only.
- **Your context is not storage.** If a stage is long, write intermediate results to `output/` and re-read them rather than holding them in the conversation. For crawls and bulk fetches, write a script that saves the data and prints only counts and top rows.
- Skills you learned on the old team may mention @teammates or "hand to the coordinator": skip those handoff steps and do that part yourself in the matching stage.
