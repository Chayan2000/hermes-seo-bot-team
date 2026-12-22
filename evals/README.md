# Pilot evaluation: team group vs seo-pilot

The question: does one agent working in stage folders (`seo-pilot`, 1:1 chat) do the six-bot team's work as well as the team group, faster and cheaper?

The team is not changed by this test. Run each task on both setups, score them the same way, and decide from the numbers.

## Setup

- **Team (A):** the existing group chat. Give the request to seo-coordinator as you normally would.
- **Pilot (B):** a 1:1 chat with the `seo-pilot` profile in Hermes Desktop, or `hermes -p seo-pilot chat`.
- Same site, same request text, same day (GSC data changes). Use a separate working folder per run, e.g. `D:/SEO-Evals/<task>/team-1/` and `D:/SEO-Evals/<task>/pilot-1/`.
- Run every task **twice per setup** (4 runs per task). Model output varies; one run proves nothing.
- Alternate which setup goes first.
- Use a real site you are allowed to analyse. Do not put its name in this repo: the scorecard can live outside the repo, or use a code like `site-A`.

## Tasks

See [tasks.md](tasks.md): six work tasks (T1-T4 research and content, T5 technical, T6 a full kickoff using every role) and two rule tests. T6 is the hardest case for a single agent (long run, lots of data): weigh it heavily.

## Scoring (one row per run in scorecard.csv)

| Column | How to fill it |
|---|---|
| `gate_pass` | Run the gate script on every report.json the run produced (team: `<work>/<specialist>/<stage>-report.json`; pilot: `<NN>_<stage>/output/report.json`) and on any title/meta sheet. `yes` only if all pass. Running it on both setups keeps this fair: the pilot checks itself with the script, the team coordinator checks by reading. |
| `accuracy` 1-5 | Spot-check 5 numbers against GSC / the cited file. 5 = all match, 1 = invented or wrong. |
| `coverage` 1-5 | Did it cover what was asked (all pages, all stages)? |
| `specificity` 1-5 | Ready-to-copy text and named URLs vs generic advice. |
| `rules` 1-5 | Report-only (pilot: edits only when asked), no timelines, labelled data sources, folder conventions, meta length/dash rules. |
| `minutes` | Wall-clock from your first message to the final deliverable. |
| `user_turns` | Messages you had to send (approvals count). |
| `send_backs` | Times the work was redone because of a gate or quality failure (team: coordinator send-backs; pilot: gate re-runs that found failures, visible in the chat or tool log). |
| `tokens` | Total tokens across every bot involved, from each profile's `state.db` (see below). |
| `notes` | Anything that went wrong or was notably better. |

Gate command (repo copy works for scoring):

```
python skills/seo/seo-quality-gates/scripts/check_report.py report "<report.json>" --no-path-check   # if files were moved
python skills/seo/seo-quality-gates/scripts/check_report.py report "<report.json>"
python skills/seo/seo-quality-gates/scripts/check_report.py meta "<sheet.xlsx>"
```

Tokens: each profile keeps usage in `<HERMES_HOME>/profiles/<bot>/state.db` (table `session_model_usage`). For the team add up all six profiles for the sessions in the run's time window; for the pilot, only `seo-pilot`.

## Decision rule (agree it before you start)

Switch day-to-day work to the pilot only if, across T1-T6, the pilot:
- scores the same or higher on average `accuracy` and `coverage` (within 0.5), **and** does not score lower on T6, **and**
- passes both rule tests, **and**
- is clearly cheaper or faster (e.g. 30% fewer tokens or minutes).

If it wins on T1-T5 but loses on T6, use the pilot for single-topic jobs and the team for full audits. If quality drops overall, keep the team and keep only the parts that helped (the gate script and stage folders can be given to the team too).
