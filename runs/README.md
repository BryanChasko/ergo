# run logs

start with the [readme](../README.md). these files are evidence for its measured figures, not a tutorial.

## what is here

| question a reader might have | where to look |
| ----------------------------- | -------------- |
| what did one finished coding job cost? | `ergo-agent-20261204-r5/goodbye/report.json` and `goodbye/api.jsonl` |
| why did splitting the readme work? | `ergo-docs-20261204-r2/readme-audit/` and `ergo-docs-20261204-r3/readme-shard*/` |
| where did 13 jobs, 187 turns, and $0.9018 come from? | `ledger/tasks.jsonl`, filtered to the 8 runs named in [run logs](../docs/run-logs.md) |
| is `temperature` accepted? | `ergo-temperature-20261210-r1/` |
| what did nova act do? | `nova-act-20261210-r1/`, with the form in `page/index.html` |
| what do all logged calls add up to? | `ledger/calls.jsonl` and `ledger/tasks.jsonl` |

`manifest.json` keeps the model and run settings. `api.jsonl` keeps one row per model call with tokens, seconds, stop reason, and estimated cost. `report.json` keeps one row per task with status, turns, checks, and cost. `summary.json` is rebuilt from those rows. an unknown value is null, not zero.

## public copy

the working repo keeps full local logs. the public copy keeps the call and task rows behind published numbers and omits prompts, tool transcripts, worktree paths, and project-specific artifacts. it is rebuilt with `python3 scripts/export_public.py <dir>` and scanned with gitleaks before publishing.

secrets, infrastructure identifiers, and profanity fail the local check. a finding is fixed before the next run; it is not cleaned up by hand after a commit.
