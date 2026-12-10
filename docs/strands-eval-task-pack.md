# strands eval task pack (frozen)

status: frozen for the harness comparison. do not edit tasks after the
harness run starts. contextual prose may be fixed; tasks, prompts,
write paths, and acceptance may not.

owner: ergo-lab. executor: ec2 harness team. reference baseline: the
hand-rolled `ergo_lab` loop rows under `runs/ergo-docs-20261204-*/`
and `runs/ergo-agent-20261204*/` (6 docs runs over 14 tasks at
2.0389 usd in logged calls; 13 agent tasks at 187 turns, 7 done and
6 blocked, at 0.9018 usd).

## rules both arms share

- models: amazon only on amazon bedrock. text tasks default to
  `us.amazon.ergo-1.0`. no third-party model on any arm, no form,
  no exception.
- same tasks, same prompts, same staged context, same turn caps.
- the harness verifier decides pass or fail per task, identically
  across arms. model verdicts only rank; the verifier accepts.
- report per task: status, turns, tool calls, input and output
  tokens, cost usd, and the verifier output. one row per attempt.

## task 1: audit shard (text, mid-size)

- id: `audit-shard`
- context (staged, read-only): `docs/agent-toolbox-roadmap.md`
  lines 1 through 220 at the merge commit of this pack pr.
- prompt: audit the staged line range for claims that name no
  evidence file, numbers that disagree with
  `docs/cost-and-usage-projections.md`, and links that resolve
  to no file in the repo. write `.ergo/audit-pack.md` with one
  row per finding: line range, class, reason, action. do not
  edit any other file.
- write paths: `.ergo/audit-pack.md` only.
- max turns: 12.
- acceptance: the file exists, every row cites a line in the
  staged range, and every cited link target is checked.

## task 2: small code fix with a pinned test (text, code)

- id: `code-fix-small`
- context (staged, read-only): `ergo_lab/fleet.py`,
  `tests/test_bedrock_fleet.py`.
- prompt: in `ergo_lab/fleet.py`, add a `remaining()` method to
  `Budget` that returns the tokens left before the cap, never
  below 0, and returns `None` when the cap is 0 or less (no cap).
  keep every existing method and call site unchanged. add one
  focused test for the three cases in `tests/test_bedrock_fleet.py`.
  do not edit any other file.
- write paths: `ergo_lab/fleet.py`, `tests/test_bedrock_fleet.py`.
- max turns: 16.
- acceptance: `python3 -m pytest tests/test_bedrock_fleet.py`
  exits 0 and the new test fails against the unpatched file.

## task 3: forced tool-use judge call (text, structured output)

- id: `judge-call`
- context (staged, read-only): `docs/bedrock-fleet-field-notes.md`,
  section on maxTokens floors.
- prompt: call bedrock converse once on `us.amazon.ergo-1.0`
  with a forced tool use that records a pose verdict with a
  strict pass or fail enum for the fixed candidate text in
  the appendix below. budget maxTokens at 1024. record the
  request and response json, tokens, seconds, and cost.
- write paths: `.ergo/judge-pack.json` only.
- max turns: 6.
- acceptance: stop reason is tool use, the verdict block is
  present and schema-valid, and usage reconciles with cost.

## appendix: judge task input

candidate text, sent verbatim as the user message:

```text
sign: hello. right hand open and flat, palm facing out, fingertips
touching the right temple. the hand moves outward and away from the
head about 15 cm, then stops. the left arm hangs relaxed at the side.
the right elbow stays outside the torso outline in every frame.
```

tool schema, forced with `toolChoice` set to this tool:

```json
{
  "name": "record_verdict",
  "inputSchema": {
    "json": {
      "type": "object",
      "properties": {
        "verdict": { "type": "string", "enum": ["pass", "fail"] },
        "reason": { "type": "string" }
      },
      "required": ["verdict", "reason"],
      "additionalProperties": false
    }
  }
}
```

## out of scope

- no image judging on any arm. vision models are not part of
  this pack.
- no harness changes in this repo. the harness team owns its
  rig, its verifier implementations, and its results format.
- no retuning of prompts between arms. a defect found mid-run
  stops the run and re-freezes the pack.

## deliverable back to the ergo repo

- a like-for-like table: task by arm with status, turns, cost,
  and pass rate for the hand loop, strands python, and
  strands rust.
- the harness run ids or report paths behind every row.
- a note on where the rust v0 sdk helped or blocked.
