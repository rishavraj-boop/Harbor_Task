# Model runs on these 10 tasks

These are the model runs from OriginBench 1.1 for the 10 Harbor tasks in this repo. Each model ran every task 3 times.

- **Reward** is the share of the hidden tests that pass (0.0 to 1.0).
- **Solved** means a reward of exactly 1.0.
- All models ran at **medium** effort. Grok 4.7 had a 60-minute agent limit. Gemini 4 Argon ran through its CLI with a 60-minute limit (120 minutes on zod).
- No model fully solved any of these 10 tasks in 195 runs.

## Mean reward per task (3 runs each)

| Task | GPT-6.1 | Claude Opus 5.5 | Claude Fable 5.1 | Muse Wonder 1.0 | Muse Spark 1.3 | Grok 4.7 | Gemini 4 Argon |
|---|---|---|---|---|---|---|---|
| comrak-v059-release | 0.75 | 0.60 | 0.60 | 0.62 | 0.40 | 0.18 | – |
| fmt-v1220-release | 0.83 | 0.81 | 0.74 | 0.74 | 0.63 | 0.59 | – |
| jq-v182-release | 0.51 | 0.50 | 0.51 | 0.25 | 0.38 | 0.00 | 0.02 |
| markdig-v142-release | 0.63 | 0.26 | 0.27 | 0.28 | 0.23 | 0.25 | 0.00 |
| minijinja-v302-release | 0.70 | 0.35 | 0.20 | 0.66 | 0.06 | 0.00 | 0.00 |
| ocamlformat-v029-release | 0.26 | 0.31 | 0.28 | 0.27 | 0.33 | 0.23 | 0.00 |
| pugixml-v116-release | 0.93 | 0.95 | 0.93 | 0.92 | 0.92 | 0.93 | – |
| tml-v1332-release | 0.98 | 0.94 | 0.95 | 0.98 | 0.96 | 0.92 | – |
| toml11-v440-release | 0.76 | 0.50 | 0.24 | 0.24 | 0.25 | 0.19 | – |
| zod-v46-release | 0.78 | 0.68 | 0.65 | 0.79 | 0.67 | 0.47 | 0.23 |
| **All (solved / runs)** | **0.712** (0/30) | **0.592** (0/30) | **0.537** (0/30) | **0.575** (0/30) | **0.481** (0/30) | **0.375** (0/30) | **0.051** (0/15) |

Gemini 4 Argon was only run on the 5 tasks that were in OriginBench 1.0.

## Files

All 195 runs have logs. For GPT-6.1 on 5 tasks the logs come from runs made on this machine rather than the scored runs (see "Notes on GPT-6.1 logs" below).

- `results.csv`: one row per run, with reward, solved, wall time, shell calls, token counts, cost in USD (list price, where known) and the path to its logs.
- `summary.csv`: mean reward, best reward and solved count per task and model.
- `manifest.json`: maps each run to the Harbor trial it came from.
- `<task>/<model>/run-<n>/`: the logs of one run:
  - `agent/session/trajectory.jsonl(.gz)`: the full agent transcript.
  - `agent/session/tools.tar.gz`: the full output of every tool call.
  - `agent/session/prompt.txt`, `launch.json`, `result.json`, `stderr.log`: what the agent was given and how it ended.
  - `agent/usage.json`: tokens, wall time and shell calls.
  - `verifier/`: the hidden-test results and the reward (`reward.txt`, `score.json`, test logs; `chunks.tar.gz` holds per-chunk test output).
  - `trial.log`, `result.json`, `config.json`: the Harbor trial record.
  - Gemini runs have `agent/agent-stream.ndjson` instead of a trajectory.

Large files are gzipped. The agent's working copy of the repo and its build output are left out. Home-directory paths have been replaced with `/home/user`.

## Notes on GPT-6.1 logs

- The scored GPT-6.1 runs on comrak, fmt, pugixml, tml and toml11 were made on another machine, and their logs are not here. The rewards in `results.csv` are those scored runs; the logs come from GPT-6.1 runs on this machine.
  - For **pugixml, tml and fmt**, `<task>/gpt-6.1/` holds the 3 GPT-6.1 runs made on this machine instead. pugixml scored exactly the same (0.95, 0.90, 0.95). tml scored 0.98, 0.98, 0.93 against 0.98, 0.97, 0.98 scored. fmt scored 0.90, 0.90, 0.87 against 0.84, 0.80, 0.84 scored. The `logs_note` column in `results.csv` says this on each row.
  - For **comrak**, `comrak-v059-release/gpt-6.1/` holds 3 GPT-6.1 reruns made on this machine on 2026-12-07 (same model, medium effort). They scored 0.73, 0.73, 0.72 against 0.74, 0.75, 0.77 scored.
  - For **toml11**, `toml11-v440-release/gpt-6.1/` holds 3 GPT-6.1 reruns made on this machine on 2026-12-07 (same model, medium effort). They scored 0.76, 0.76, 0.78 against 0.76, 0.75, 0.76 scored.

## Other gaps
- Muse Wonder and Muse Spark have no cost figure. GPT-6.1 on those 5 tasks has no token or time figures.
