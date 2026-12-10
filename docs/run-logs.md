# run logs and the ledger

status: in use
date: 2026-12-10
owner: ergo-lab

every number this repo publishes about ergo comes from a committed run log. this file says what each run records, how the logs stay safe to commit, and how the ledger turns them into comparisons between runs. story told in [readme](../README.md).

## what a run records

each run writes a folder under `runs/<run>/`. the agent harness (`ergo_lab/agent.py`) and the fleet runner (`ergo_lab/fleet.py`) write these text files:

| file                      | one row per                  | key fields                                                                                                           |
| ------------------------- | ---------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `manifest.json`           | run                          | model, tasks, turn limits                                                                                            |
| `<task>/api.jsonl`        | model call or failed attempt | turn, attempt, status, stop reason, input, output, cache read and cache write tokens, seconds, estimated cost, error |
| `<task>/transcript.jsonl` | tool call or assistant reply | turn, tool, input, output, error flag                                                                                |
| `<task>/report.json`      | task                         | status (done or blocked), finished, tests, checks, gate, turns, tool calls, usage, cost, blocked reason              |
| `api_usage/<task>.jsonl`  | fleet call or failed attempt | attempt, status, usage, seconds, usable reply                                                                        |
| `summary.json`            | run                          | totals and failures                                                                                                  |

images, animation clips, and pid files stay local; `.gitignore` keeps only text under `runs/`.

## rules

these follow common practice for agent tracing: the [opentelemetry gen_ai conventions](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/README.md) for field names, and the redact-before-write and never-zero rules described in [tracing for coding agents](https://dev.to/gosha70/tracing-for-coding-agents-that-redacts-before-it-writes-and-never-reportsan-unknown-as-a-zero-159h).

1. **redact when writing.** every log writer passes text through `ergo_lab.runlog.redact`, which turns local home paths into `~`, aws account ids into `<account>`, ec2 instance ids into `<instance>`, and private host names into `gpu-host` or `file-host`. nothing is cleaned up later by hand.
2. **block secrets and profanity at push.** `bin/check` runs `python3 -m ergo_lab.runlog check runs`. it fails on aws access key ids, secret key and session token fields, bearer tokens, bedrock api keys, private keys, profanity, unredacted identifiers, or a stale ledger. a finding is a writer bug: fix the writer, then the log.
3. **unknown is null, never zero.** a field the run did not capture stays null in the ledger. a zero means zero was measured.
4. **keep the denominator.** runs with model calls but no task reports still appear in the summary, so total spend is never smaller than what was billed.
5. **keep raw rows.** summaries are built from the jsonl rows. rows are not rewritten into prose or deleted when a run goes badly; blocked and failed rows are the most useful ones.
6. **one change per run.** a new run changes one thing from the run it is compared with (task size, `maxTokens`, staged context, prompt) and says which in its manifest or in [STATUS.md](../STATUS.md).

## public export

`python3 scripts/export_public.py <dir>` writes a public copy with no private git history. it keeps the call and task rows behind the published figures and omits task prompts, tool transcripts, worktree paths, and project-specific artifacts. summaries are rebuilt from the sanitized rows, so the published totals can still be checked. the export has no git history: changing the working repo from private to public would expose every earlier commit, including raw tool output and a fake aws key in test history.

run `gitleaks dir <dir>` and `python3 scripts/check_public.py <dir>` against the export before publishing. a finding stops the release.

## the ledger

```bash
python3 -m ergo_lab.runlog ledger runs    # rebuild runs/ledger/calls.jsonl and tasks.jsonl
python3 -m ergo_lab.runlog summary runs   # per-run calls, cost, tasks done, cost per done task
python3 -m ergo_lab.runlog check runs     # secrets, profanity, redaction, ledger freshness
python3 -m ergo_lab.runlog scrub runs     # one-time cleanup of logs written before redaction
```

`calls.jsonl` has one row per model call: run, task, turn, attempt, status, `gen_ai.request.model`, `gen_ai.response.finish_reason`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, cache tokens, seconds, estimated cost, error, and the source file. `tasks.jsonl` has one row per agent task from its `report.json`.

## what the ledger shows today

built 2026-12-10 from 35 run folders:

- 635 call rows: 621 succeeded, 14 failed. 10 failures are `[Errno 7] Argument list too long: 'aws'`, from the early harness that passed requests on the command line; the harness now writes each request to a short-lived file. the other 4 are the planned temperature rejections in `ergo-temperature-20261210-r1`.
- $5.4313 in estimated cost across every logged call: $5.377 on bedrock and $0.0539 on nova act, whose rows are billed by agent time, not tokens.
- 41 agent tasks with reports: 29 done, 12 blocked.
- 13 run folders, $1.7029 of the total, have calls but no task reports (fleet runs, the hello smoke, early agent rounds, the temperature test, and the nova act check).
- the readme's 13-job figure is the 8 agent runs `ergo-agent-20261204-r4`, `r5`, `r6-hello`, `r8-question`, `r10-question`, `r11-friend`, `r14-friend`, and `r15-friend`. their call rows sum to 187 turns and $0.9018, which matches the field notes.

## the improvement loop

1. pick one lever from the [field notes](bedrock-fleet-field-notes.md): task size, output budget, staged context, parallel workers, or the verifier.
2. run the same tasks with that one change.
3. rebuild the ledger and compare `summary` rows: tasks done, turns, cost per done task, and failed calls.
4. record the result in STATUS.md with the run names, and update the field notes when the result changes a rule.
