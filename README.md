# Hermes SEO Bot Team

A 6-bot SEO team for Hermes Agent: one coordinator that enforces checkpoints and
quality gates, plus 5 specialists, each scoped to one part of SEO work.

## Roster

| Profile | Role | Primary model | Fallback 1 | Fallback 2 |
|---|---|---|---|---|
| `seo-coordinator` | Orchestrator — only bot that talks to the user | NVIDIA Nemotron 3 Ultra | Claude Sonnet 4.6 | GPT-5.6 Terra |
| `seo-researcher` | Audits, keyword research, competitor analysis, technical checks | NVIDIA Nemotron 3 Ultra | Claude Haiku 4.5 | GPT-5.6 Luna |
| `seo-writer` | Content briefs, on-page optimization, meta tags, copy | NVIDIA Nemotron 3.5 Lightning | Claude Haiku 4.5 | GPT-5.6 Luna |
| `cro-specialist` | Conversion optimization, UX audits, CRO tests | NVIDIA Nemotron 3.5 Lightning | Claude Haiku 4.5 | GPT-5.6 Luna |
| `digital-pr` | Link building, outreach, brand mentions, citations | NVIDIA Nemotron 3.5 Lightning | Claude Haiku 4.5 | GPT-5.6 Luna |
| `tech-auditor` | Site speed, Core Web Vitals, schema, crawlability, indexation | NVIDIA Nemotron 3 Ultra | Claude Haiku 4.5 | GPT-5.6 Luna |

NVIDIA is primary for every bot (free tier). Fallback only triggers if NVIDIA
errors or rate-limits, so Claude/OpenAI subscription usage stays minimal.
Claude is listed before OpenAI in every chain (cheaper/preferred when a
fallback is actually needed).

## How the team works

1. **Only the coordinator replies to the user** in group chat. It never does
   SEO work itself — it breaks the goal into stages and assigns each to the
   right specialist.
2. **Mandatory checkpoints**: every specialist does RESEARCH → PAUSE for user
   approval → IMPLEMENT → REPORT → repeat. No specialist jumps straight to
   making changes.
3. **Structured output**: every specialist returns JSON (stage, findings,
   evidence paths, severity, recommendation, effort, summary) — see
   `skills/seo/seo-output-validator/SKILL.md` for the schema.
4. **Quality gates**: the coordinator checks structure, evidence, completeness,
   no-hallucination, and actionability before showing a specialist's report to
   the user — see `skills/seo/seo-quality-gates/SKILL.md`.
5. **Workflow templates**: Full Site Audit, New Page Launch, Content Refresh,
   Local SEO Campaign — see `skills/seo/seo-workflow-orchestrator/SKILL.md`.

## Setting this up on a new device

```bash
git clone https://github.com/Chayan2000/hermes-seo-bot-team.git
cd hermes-seo-bot-team
bash setup.sh
```

The script copies configs and skills, then prints the manual steps you still
need to do (add API keys, connect Claude/OpenAI once, recreate the group chat
in the Desktop app — Hermes groups are UI-only, there's no CLI import).

**Secrets are never in this repo.** Each profile needs its own `.env` — the
script creates one from `.env.example`; fill in the real keys yourself on each
device.

## Files

- `profiles/<bot>/config.yaml` — model, fallback chain, system prompt, MCP
  servers, compression threshold (0.3 — lower than default since 3 of the 6
  bots run on a 1M-token-context model where that threshold is effective;
  the 3 Nemotron Ultra bots run a 128K-context model where Hermes floors
  compaction at 75% regardless, so 0.3 is a harmless no-op for them).
- `skills/seo/` — the 3 custom skills that make the team's checkpoint/handoff
  protocol work (orchestrator, quality gates, output validator). The other
  ~40 SEO reference skills (audit, schema, local, backlinks, etc.) come from
  the `hermes-seo` plugin, reinstalled by `setup.sh` — not duplicated here.
- `.env.example` — template for the secrets each profile needs locally.
- `setup.sh` — restore script for a new device.

## Known limits

- Hermes Desktop caps a group chat at 6 members. Don't add the main/default
  Hermes bot alongside this roster.
- Groups themselves (membership, name) are Desktop-UI-only — no config file
  to copy for that part; recreate manually after running `setup.sh`.
- OpenAI/Codex fallback uses ChatGPT subscription OAuth, not an API key —
  reconnect it per device via the Desktop app's Connected Providers screen.
