# Hermes SEO Bot Team

SEO agents that research, audit and write reports. They never change a website
on their own: seo-pilot edits one only when you ask it to, and the six-bot team
never does. There are two versions:

- **seo-pilot**: one agent that does the whole job. It runs in **Claude Code,
  Antigravity, Codex, Gemini CLI or Hermes**. Start here.
- **The six-bot team**: a coordinator and five specialists in a group chat. It
  runs in **Hermes** only.

## Quick start

You need [Python](https://www.python.org/downloads/) 3.12 or later, and one of
the AI tools below, installed and signed in to your own account. On macOS and
Linux, type `python3` wherever this guide says `python`.

### 1. Download this repo

```bash
git clone https://github.com/Chayan2000/hermes-seo-bot-team.git
cd hermes-seo-bot-team
python -m pip install openpyxl
```

No Git? Click **Code > Download ZIP** on GitHub, unzip it, open a terminal in
that folder and run the last line. (`openpyxl` lets the quality check read Excel
files.)

### 2. Connect Google Search Console and GA4 (optional)

You can skip this and come back later. Without it, seo-pilot still works, but
stages that need Google data are skipped, marked as blocked, or ask you for an
export.

1. Install the Google connector, with the same `python` you'll use in step 3:

   ```bash
   python -m pip install https://github.com/Chayan2000/google-search-analytics-mcp/archive/refs/heads/main.zip
   ```

2. In the [Google Cloud console](https://console.cloud.google.com/), create a
   project and turn on these APIs: **Google Search Console API**, **Google
   Analytics Data API** and **Google Analytics Admin API**.
3. Set up the OAuth consent screen. If the app is in testing mode, add your own
   Google address as a test user.
4. Create an **OAuth client ID** of type **Desktop app** and download its JSON
   file. Keep it somewhere safe outside this folder, and never share it.

The connector only asks for read-only access.

### 3. Install seo-pilot in your tool

| Tool | Install | Start |
|---|---|---|
| [Claude Code](#using-seo-pilot-in-claude-code) | `python setup_claude_code.py` | `/seo-pilot` |
| [Antigravity](#using-seo-pilot-in-antigravity) | `python setup_antigravity.py` | `/seo-pilot` |
| [Codex](#using-seo-pilot-in-codex) | `python setup_codex.py` | `$seo-pilot` |
| [Gemini CLI](#using-seo-pilot-in-gemini-cli) | `python setup_gemini_cli.py` | `/seo-pilot` |
| [Hermes](#setting-this-up-on-a-new-device) (also installs the six-bot team) | `bash setup.sh` | Chat with `seo-pilot` |

If you did step 2, add the path to your JSON file:

```bash
python setup_claude_code.py --oauth-client "/path/to/client_secret.json"
```

For Hermes, set `GOOGLE_OAUTH_CLIENT_FILE` instead, as shown in its section.

**Keep every project in one folder (optional).** Set `OBSIDIAN_VAULT_PATH` when
you run any of the installers, for example
`OBSIDIAN_VAULT_PATH="/path/to/vault" python setup_claude_code.py` (in
PowerShell, run `$env:OBSIDIAN_VAULT_PATH="C:/path/to/vault"` first). It can be an
Obsidian vault or any other folder. The bots then save each project in the
client's folder there and stop asking where to save. If you ask for files
somewhere else, they put an extra copy there. Set it each time you rerun a Python
installer; `setup.sh` remembers it.

### 4. Use it

Restart the tool, open a folder for your client and type a site and a goal:

```text
/seo-pilot example.com full audit
/seo-pilot example.com keyword research for "emergency plumber", UK
/seo-pilot example.com rewrite titles and meta descriptions for the service pages
```

1. It replies with a numbered plan and the working folder. Approve or change
   them.
2. It does one stage at a time, saves the files, and gives you a short summary.
   Say `go` for the next stage, or tell it what to change.
3. At the end you get a client summary (Word) and an action list (Excel).

The first time it reads Google data, a browser opens for you to sign in. Your
tool may also ask permission to use the Google connector.

See a real example: [sample audit of boostitjunior.in](examples/boostitjunior/README.md),
made with public data only.

Check the findings before you send them to a client: AI can make mistakes.

### Updating

Run `git pull` (or download the ZIP again), then run your installer again. Your
previous copy is backed up first.

### If something goes wrong

| Problem | Fix |
|---|---|
| The command isn't there | Restart the tool completely. In Codex, type `$seo-pilot`, not `/seo-pilot`. |
| It says Google isn't connected | Do step 2, then run the installer again with `--oauth-client`, using the same `python` for both. |
| You added the JSON file later, but the installer says "already registered" | Run `claude mcp remove google_search_analytics --scope user` or `codex mcp remove google_search_analytics`, then run the installer again. |
| Google says access is blocked | Add your Google address as a test user on the OAuth consent screen. |
| You have to sign in to Google again every week | Google ends sign-ins after 7 days while an OAuth app is in testing mode. |
| In Codex on Windows, every command fails with a "sandbox" error | Restart Codex and accept its sandbox setup prompt. |

Still stuck? [Open an issue](https://github.com/Chayan2000/hermes-seo-bot-team/issues)
with the tool, your operating system and the error text. Leave out keys and
client data.

## The six-bot team

One coordinator plans the work and enforces checkpoints and quality gates; five
specialists each cover one part of SEO. Unlike seo-pilot, the team always works in
**report-only mode**: it researches, analyses and writes reports for a client or
manager to act on.

## Roster

| Profile | Role | Primary model | Fallback 1 | Fallback 2 | Fallback 3 |
|---|---|---|---|---|---|
| `seo-coordinator` | Plans, assigns, checks, presents. The only bot that talks to the user | Claude Sonnet 5.6 | Claude Haiku 5.5 | NVIDIA Nemotron 3 Ultra | GPT-5.6 Terra |
| `seo-researcher` | Keyword research, intent, competitor and keyword gaps, GSC/GA4 baselines, ranking reports | Claude Sonnet 5.6 | Claude Haiku 5.5 | NVIDIA Nemotron 3 Ultra | GPT-5.6 Luna |
| `seo-writer` | Content audits and E-E-A-T, briefs, titles, meta descriptions, headings, keyword-to-URL mapping | Claude Sonnet 5.6 | Claude Haiku 5.5 | NVIDIA Nemotron 3 Ultra | GPT-5.6 Luna |
| `cro-specialist` | Conversion paths, forms and CTAs, trust signals, UX audits, GA4 funnels, CRO test ideas | Claude Sonnet 5.6 | Claude Haiku 5.5 | NVIDIA Nemotron 3 Ultra | GPT-5.6 Luna |
| `digital-pr` | Backlink profile, link-building angles, citations and NAP, brand mentions, outreach lists | Claude Sonnet 5.6 | Claude Haiku 5.5 | NVIDIA Nemotron 3 Ultra | GPT-5.6 Luna |
| `tech-auditor` | Crawlability, indexation, speed and Core Web Vitals, schema, redirects, sitemaps, robots.txt | Claude Sonnet 5.6 | Claude Haiku 5.5 | NVIDIA Nemotron 3 Ultra | GPT-5.6 Luna |

Model IDs: `claude-sonnet-5-6`, `claude-haiku-5-5`, and NVIDIA's
`nvidia/nemotron-3-ultra-550b-a55b`.

Claude Sonnet 5.6 is primary for every bot, so nearly all usage goes to
Anthropic. Each fallback triggers only when the model before it errors or
rate-limits. Because every bot shares the same primary, an Anthropic outage
moves the whole team to Haiku, then to NVIDIA, at once.

## How the team works

1. **Only the coordinator replies to the user** in the group chat. It breaks
   the goal into stages and assigns each one to a specialist by @mention.
2. **Checkpoints**: after every stage the coordinator presents the result and
   waits for "continue" / "approved" / feedback before assigning the next.
3. **Report-only**: no bot edits sites, CMS content, code, DNS or GSC/GA4
   settings, or sends outreach. Recommendations are specific and ready to copy
   (exact titles, meta text, JSON-LD), with a priority but no timelines.
4. **Structured output**: every specialist saves its findings as JSON (stage,
   findings, evidence, severity, recommendation, effort, summary) in
   `<working folder>/<specialist>/<stage>-report.json`, as defined in
   `skills/seo/seo-output-validator/SKILL.md`, and posts only a short
   plain-text handoff with the file paths in the chat. Specialists never
   message each other. Evidence is an absolute file path, a URL, or an API
   reference with its date.
5. **Quality gates**: the coordinator checks structure, evidence, completeness,
   no-hallucination and actionability before the user sees a report
   (`skills/seo/seo-quality-gates/SKILL.md`).
6. **Folders**: for each project the coordinator agrees a reports folder (final
   Excel/Word deliverables only) and a working folder; each specialist saves its
   files in `<working folder>/<its profile name>/`.
   With `OBSIDIAN_VAULT_PATH` set, both are inside that folder.
7. **Workflow templates**: Full Site Audit, Parallel Initial Analysis, New Page
   Launch, Content Refresh, Local SEO Campaign
   (`skills/seo/seo-workflow-orchestrator/SKILL.md`).

## Pilot: one agent with stage folders (`seo-pilot`)

An experiment, not part of the group. `seo-pilot` does all six bots' jobs
itself, in a 1:1 chat, instead of a coordinator handing work to specialists. The idea comes from Anthropic's guidance that one agent with
skills often beats an orchestrator with subagents, and from the "folders as
workflow" pattern (a numbered folder per stage, each with a `CONTEXT.md` naming
its inputs, process and outputs).

- **Scope**: everything the team covers. One stage skill per specialist role:
  `seo-research-stage`, `seo-writing-stage`, `seo-technical-stage`,
  `seo-cro-stage` and `seo-pr-stage`. The workflow skill covers the
  coordinator's planning, gates and synthesis, and has the same workflow
  templates (full audit, kickoff, new page, refresh, local SEO, and more), run
  as stages in order.
- **Guides for common jobs**: the pilot's skills also hold step-by-step guides in
  their `references/` folders: editing a WordPress or Contentful site, developer
  handover, comparing a monthly plan with a work log, checks before delivery,
  writing blogs, service pages and shop category pages, feature images, keyword
  volumes and Google Trends, alt text and internal links, Google Business
  Profile services, sites that block crawlers, and reading Search Console, GA4 or
  Semrush through your own signed-in Chrome.
- **Model**: Claude Opus 5.6 (`claude-opus-5-6`), then Claude Sonnet 5.6, Claude
  Haiku 5.5, NVIDIA Nemotron 3 Ultra and GPT-5.6 Terra as fallbacks.
- **How it works**: `skills/seo/seo-pilot-workflow/SKILL.md`. Each project gets
  `<folder>/CONTEXT.md` plus `01_<stage>/`, `02_<stage>/`, ... each with its own
  `CONTEXT.md` and an `output/` folder holding `report.json` (same schema as the
  team), `report.md` and the data. The bot re-reads these files at every stage,
  and the user can edit them between stages.
- **Gates by script**: before showing a stage, the bot runs
  `skills/seo/seo-quality-gates/scripts/check_report.py` on its report and any
  title/meta sheet, and fixes the files until the script passes.
- **Same rules**: evidence for every finding, priority but no timelines, user
  approval between stages.
- **Actions**: report-only by default. If you explicitly ask, it makes website
  changes or sends emails instead of refusing. It tells you before each change,
  logs the old value in `change-log.csv` and checks the live page. It asks first
  only for hard-to-undo steps you did not name.
- **Testing it**: `evals/` has 4 tasks, a rule test and a scorecard for
  running the same requests through the team and the pilot. Decide from the
  results whether to fold more specialists in.

## Setting this up on a new device

This section is for Hermes. For other tools, see [Quick start](#quick-start).

From Git Bash (Windows) or a terminal (macOS/Linux):

```bash
git clone https://github.com/Chayan2000/hermes-seo-bot-team.git
cd hermes-seo-bot-team
GOOGLE_OAUTH_CLIENT_FILE=/path/to/client_secret.json bash setup.sh
```

The script:

- finds the Hermes home (asks `hermes config path`; falls back to
  `%LOCALAPPDATA%\hermes` on Windows, `~/.hermes` elsewhere; override with
  `HERMES_HOME`);
- installs the `hermes-seo` plugin and the Google Search Console / GA4 MCP
  server (clones the public `google-search-analytics-mcp` repo if it is not
  installed);
- installs each profile's `config.yaml` (backing up any existing one) and pins
  the MCP server's `python` to this device's interpreter (override with
  `PYTHON`). For `seo-pilot` it also fills in the gate script's absolute path;
- copies the custom skills into **every** profile, because each profile reads
  only its own `skills/` folder. If the researcher and writer profiles already
  hold skills they learned on this device, the pilot gets a copy of the general
  ones;
- creates each profile's `.env` from `.env.example` and fills in
  `GOOGLE_OAUTH_CLIENT_FILE` if you passed it;
- writes `OBSIDIAN_VAULT_PATH`, if set, into every bot's instructions as the
  folder for all projects;
- prints the manual steps that remain: API keys, connecting Claude/OpenAI once,
  restarting the gateway, verification commands, and recreating the group chat
  (Hermes groups are UI-only, with no CLI import).

**Secrets are never in this repo.** Each profile has its own `.env`; fill in the
real keys on each device.

## Using seo-pilot in Claude Code

seo-pilot also runs in Claude Code (the CLI, or the extension in VS Code,
Antigravity and other editors), with no Hermes needed. The six-bot team needs
Hermes's group chat, so it stays Hermes-only.

```bash
GOOGLE_OAUTH_CLIENT_FILE=/path/to/client_secret.json python setup_claude_code.py
```

Then restart Claude Code, open any folder and type
`/seo-pilot example.com full audit`. The installer:

- copies every skill in `skills/seo/` to `~/.claude/skills/`, so the skills
  work in every folder, not only this repo;
- writes `~/.claude/skills/seo-pilot/SKILL.md`, the `/seo-pilot` command. It
  holds seo-pilot's system prompt, taken from
  `profiles/seo-pilot/config.yaml`, with the gate script's path filled in, plus
  a short note mapping Hermes terms to Claude Code (`skill_view` to the Skill
  tool, `web_search` to WebSearch, GSC tool names). The command only runs when
  you type it, so its rules never take over other work;
- registers the Google Search Console / GA4 MCP server at user scope, unless
  it's already registered. It reuses the Google sign-in Hermes already made on
  this device.

Re-run the installer after changing a skill or seo-pilot's prompt. Earlier
copies are moved to `~/.claude/skills-backup/<UTC time>/`. The model is
whatever the Claude Code session uses: pick Opus with `/model` to match Hermes.
There's deliberately no `CLAUDE.md` in this repo with seo-pilot's rules,
because those rules would block bot maintenance work here.

## Using seo-pilot in Antigravity

seo-pilot also runs in Google Antigravity's own agent, as a plugin. (Claude Code
inside Antigravity uses the Claude Code setup above instead.)

```bash
GOOGLE_OAUTH_CLIENT_FILE=/path/to/client_secret.json python setup_antigravity.py
```

Then restart Antigravity, open any folder and type
`/seo-pilot example.com full audit`. The installer builds
`~/.gemini/config/plugins/seo-pilot/`, which holds the skills, the
`/seo-pilot` command (only runs when you type it) and the Google Search Console
/ GA4 MCP server. It doesn't touch your own `mcp_config.json` or other plugins.

- Turn it on or off, or remove it, on Antigravity's plugin page.
- Re-run the installer after changing a skill or seo-pilot's prompt. The
  previous plugin is copied to `~/.gemini/config/plugins-backup/<UTC time>/`,
  and the OAuth file path is remembered.
- Antigravity asks before the first use of a Google tool.
- `agy plugin validate --strict` warns about tool names over 26 characters.
  That's harmless here: this server's longest is 20.

## Using seo-pilot in Codex

seo-pilot also runs in OpenAI Codex: the desktop app, the command line and the
editor extension, which share one setup.

```bash
GOOGLE_OAUTH_CLIENT_FILE=/path/to/client_secret.json python setup_codex.py
```

Then restart Codex, open any folder and type `$seo-pilot example.com full audit`
(`$`, not `/`; you can also pick it from the skills list). The installer:

- copies the skills to `~/.agents/skills/` and adds the `seo-pilot` command,
  which only runs when you name it;
- registers the Google Search Console / GA4 MCP server in
  `~/.codex/config.toml` with `codex mcp add`, unless it's already registered.
  The old config is copied to `config.toml.bak-<UTC time>` first. If it can't
  find the `codex` program, it prints the lines to add yourself.

Re-run the installer after changing a skill or seo-pilot's prompt. Earlier
copies are moved to `~/.agents/skills-backup/<UTC time>/`.

## Using seo-pilot in Gemini CLI

Google moved personal accounts (free, AI Pro and AI Ultra) from Gemini CLI to
Antigravity's `agy` command line on 18 June 2026. With one of those, use the
Antigravity setup above. This one is for Gemini CLI with an API key, Vertex AI
or a Code Assist licence.

```bash
npm install -g @google/gemini-cli
GOOGLE_OAUTH_CLIENT_FILE=/path/to/client_secret.json python setup_gemini_cli.py
```

Run it in a terminal: Gemini CLI asks you to trust the extension's folder and
confirm what it installs. Then restart Gemini CLI, open any folder and type
`/seo-pilot example.com full audit`.

- The installer builds the extension in `~/.gemini/seo-pilot-extension/` and
  installs it with `gemini extensions install`. It holds the skills, the
  `/seo-pilot` command and the Google Search Console / GA4 MCP server.
- Re-run it after changing a skill or seo-pilot's prompt. The installed copy is
  saved to `~/.gemini/extensions-backup/<UTC time>/` first.
- Gemini CLI also reads Codex's `~/.agents/skills/`. If you use both, re-run
  both installers after a change, because Codex's copies win, and run
  `gemini skills disable seo-pilot` to hide Codex's version of the command.

## Saving chats to Obsidian (optional)

`scripts/chats_to_obsidian.py` saves every Hermes chat as a Markdown note in
your vault: `Chats/<Project>/<date> <title>.md`, plus an index per project. It
only reads the Hermes databases, removes keys and passwords it recognises, and
leaves out raw tool results.

1. Set `OBSIDIAN_VAULT_PATH` in the main Hermes `.env`.
2. Copy the script to the `scripts/` folder in your Hermes home.
3. Schedule it:
   `hermes cron create "every 5m" --name "Save chats" --no-agent --script chats_to_obsidian.py --deliver local`

Chats follow the project they are filed under in the Hermes app. To sort the
others by keyword, add a `chats_to_obsidian.json` to your Hermes home; the top of
the script shows the format. If a run fails, `Chats/BACKUP PROBLEM.md` appears in
the vault.

## Files

- `profiles/<bot>/config.yaml`: model, fallback chain, system prompt, MCP
  server, compression threshold (0.3). The MCP server's `command` is stored as
  plain `python` (setup.sh replaces it) and its OAuth file as
  `${GOOGLE_OAUTH_CLIENT_FILE}`, which Hermes fills in from the profile's `.env`.
  (Hermes passes an MCP server only the env vars listed in its `env:` block, not
  the whole `.env`.)
- `skills/seo/`: the custom skills. The team uses 3: the coordinator gets
  `seo-workflow-orchestrator`, `seo-quality-gates` and `seo-output-validator`;
  the specialists get the last two. The pilot gets those 3 plus
  `seo-pilot-workflow` and the five `seo-*-stage` skills. The other
  ~40 SEO reference skills come from the `hermes-seo` plugin, which setup.sh
  installs.
- `skills/seo/seo-quality-gates/scripts/check_report.py`: the gate checker
  (`report` for report JSON, `meta` for title/meta sheets). Standard library
  only, plus `openpyxl` for `.xlsx`. Tests are in `tests/`:
  `python -m unittest discover -s tests`.
- `skills/seo/*/scripts/`: helpers the pilot runs for those guides. Some need
  extra Python packages:
  `python -m pip install websockets pandas python-docx pillow requests`
  (`websockets` for the Chrome scripts, `pandas` for the crawl and index checks,
  `python-docx` for Word files, `pillow` for feature images, `requests` for
  Google Trends). `keyword_planner_pull.py` also needs a Keyword Planner MCP
  server, which this repo does not include: put its start command in
  `KEYWORD_PLANNER_MCP`.
- `scripts/chats_to_obsidian.py`: saves chats to an Obsidian vault (see above).
- `evals/`: team-vs-pilot test tasks and scorecard.
- `.env.example`: template for the per-profile secrets.
- `setup.sh`: restore script for a new device.
- `setup_claude_code.py`: installs seo-pilot into Claude Code (see above).
- `setup_antigravity.py`: installs seo-pilot into Antigravity as a plugin (see
  above). It reuses code from `setup_claude_code.py`.
- `setup_codex.py`: installs seo-pilot into Codex (see above). It also reuses
  code from `setup_claude_code.py`.
- `setup_gemini_cli.py`: installs seo-pilot into Gemini CLI as an extension (see
  above). It reuses code from the Claude Code and Antigravity installers.

## Known limits

- Hermes Desktop caps a group chat at 6 members. Don't add the main/default
  Hermes bot or `seo-pilot` alongside this roster.
- Groups themselves (membership, name) are Desktop-UI-only; recreate them
  manually after running `setup.sh`.
- Claude (the primary model) and the OpenAI/Codex fallback connect through
  the Desktop app's Connected Providers screen, not API keys in `.env`;
  reconnect both per device. Without Claude connected, every bot falls through
  to NVIDIA.
- Hermes can update a profile's skills during use. If you or the bots improve
  a skill on one device, copy it back into `skills/seo/` (and remove any client
  names, since this repo is public) before running setup.sh elsewhere, or the
  older repo copy will replace it.
- The specialists and `seo-pilot` run with `approvals.mode: "off"`, so report-only (and
  the pilot's rule to act only when asked) is enforced by their prompts, not by Hermes. `smart` mode would add a check, but it relies
  on Hermes' auxiliary model, which must have working credentials.

## License

[MIT](LICENSE)
