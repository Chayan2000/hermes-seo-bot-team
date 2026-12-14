# Hermes SEO Bot Team

A 6-bot SEO team for Hermes Agent (Desktop app): one coordinator that plans the
work, enforces checkpoints and quality gates, plus 5 specialists, each scoped
to one part of SEO. The team works in **report-only mode**: it researches,
analyses and writes reports for a client or manager to act on, and never
changes a website itself.

## Roster

| Profile | Role | Primary model | Fallback 1 | Fallback 2 |
|---|---|---|---|---|
| `seo-coordinator` | Plans, assigns, checks, presents. The only bot that talks to the user | NVIDIA Nemotron 3 Ultra | Claude Sonnet 4.6 | GPT-5.6 Terra |
| `seo-researcher` | Keyword research, intent, competitor and keyword gaps, GSC/GA4 baselines, ranking reports | NVIDIA Nemotron 3 Ultra | Claude Haiku 4.5 | GPT-5.6 Luna |
| `seo-writer` | Content audits and E-E-A-T, briefs, titles, meta descriptions, headings, keyword-to-URL mapping | NVIDIA Nemotron 3.5 Lightning | Claude Haiku 4.5 | GPT-5.6 Luna |
| `cro-specialist` | Conversion paths, forms and CTAs, trust signals, UX audits, GA4 funnels, CRO test ideas | NVIDIA Nemotron 3.5 Lightning | Claude Haiku 4.5 | GPT-5.6 Luna |
| `digital-pr` | Backlink profile, link-building angles, citations and NAP, brand mentions, outreach lists | NVIDIA Nemotron 3.5 Lightning | Claude Haiku 4.5 | GPT-5.6 Luna |
| `tech-auditor` | Crawlability, indexation, speed and Core Web Vitals, schema, redirects, sitemaps, robots.txt | NVIDIA Nemotron 3 Ultra | Claude Haiku 4.5 | GPT-5.6 Luna |

Model IDs as NVIDIA lists them: `nvidia/nemotron-3-ultra-550b-a55b` and
`nvidia/nemotron-3.5-lightning-30b-a3b`.

NVIDIA is primary for every bot (free tier). Fallback only triggers if NVIDIA
errors or rate-limits, so Claude/OpenAI subscription usage stays minimal.
Claude is listed before OpenAI in every chain.

## How the team works

1. **Only the coordinator replies to the user** in the group chat. It breaks
   the goal into stages and assigns each one to a specialist by @mention.
2. **Checkpoints**: after every stage the coordinator presents the result and
   waits for "continue" / "approved" / feedback before assigning the next.
3. **Report-only**: no bot edits sites, CMS content, code, DNS or GSC/GA4
   settings, or sends outreach. Recommendations are specific and ready to copy
   (exact titles, meta text, JSON-LD), with a priority but no timelines.
4. **Structured output**: every specialist returns JSON (stage, findings,
   evidence, severity, recommendation, effort, summary) as defined in
   `skills/seo/seo-output-validator/SKILL.md`. Evidence is an absolute file
   path, a URL, or an API reference with its date.
5. **Quality gates**: the coordinator checks structure, evidence, completeness,
   no-hallucination and actionability before the user sees a report
   (`skills/seo/seo-quality-gates/SKILL.md`).
6. **Folders**: for each project the coordinator agrees a reports folder (final
   Excel/Word deliverables only) and a working folder; each specialist saves its
   files in `<working folder>/<its profile name>/`.
7. **Workflow templates**: Full Site Audit, Parallel Initial Analysis, New Page
   Launch, Content Refresh, Local SEO Campaign
   (`skills/seo/seo-workflow-orchestrator/SKILL.md`).

## Setting this up on a new device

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
  server (clones the private `google-search-analytics-mcp` repo if it is not
  installed, so GitHub credentials are needed on the device);
- installs each profile's `config.yaml` (backing up any existing one) and pins
  the MCP server's `python` to this device's interpreter (override with
  `PYTHON`);
- copies the custom skills into **every** profile, because each profile reads
  only its own `skills/` folder;
- creates each profile's `.env` from `.env.example` and fills in
  `GOOGLE_OAUTH_CLIENT_FILE` if you passed it;
- prints the manual steps that remain: API keys, connecting Claude/OpenAI once,
  restarting the gateway, verification commands, and recreating the group chat
  (Hermes groups are UI-only, with no CLI import).

**Secrets are never in this repo.** Each profile has its own `.env`; fill in the
real keys on each device.

## Files

- `profiles/<bot>/config.yaml`: model, fallback chain, system prompt, MCP
  server, compression threshold (0.3). The MCP server's `command` is stored as
  plain `python` (setup.sh replaces it) and its OAuth file as
  `${GOOGLE_OAUTH_CLIENT_FILE}`, which Hermes fills in from the profile's `.env`.
  (Hermes passes an MCP server only the env vars listed in its `env:` block, not
  the whole `.env`.)
- `skills/seo/`: the 3 custom skills behind the team's protocol. The
  coordinator gets all three; the specialists get `seo-output-validator` and
  `seo-quality-gates`. The other ~40 SEO reference skills come from the
  `hermes-seo` plugin, which setup.sh installs.
- `.env.example`: template for the per-profile secrets.
- `setup.sh`: restore script for a new device.

## Known limits

- Hermes Desktop caps a group chat at 6 members. Don't add the main/default
  Hermes bot alongside this roster.
- Groups themselves (membership, name) are Desktop-UI-only; recreate them
  manually after running `setup.sh`.
- The OpenAI/Codex fallback uses ChatGPT subscription OAuth, not an API key;
  reconnect it per device in the Desktop app's Connected Providers screen.
- Hermes can update a profile's skills during use. If you or the bots improve
  a skill on one device, copy it back into `skills/seo/` (and remove any client
  names, since this repo is public) before running setup.sh elsewhere, or the
  older repo copy will replace it.
- The specialists run with `approvals.mode: "off"`, so report-only is enforced
  by their prompts, not by Hermes. `smart` mode would add a check, but it relies
  on Hermes' auxiliary model, which must have working credentials.
