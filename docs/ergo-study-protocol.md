# ergo study protocol

story told in [readme](../README.md). numbers and plans in this file feed the readme sections.

status: proposed; qualification blocked on 2026-12-02 at 10 of 12 tasks; no paid run or frozen manifest
date: 2026-12-02
owner: ergo-lab

## purpose

run the developer-workflow study once, with enough control and capture to support a technical report, blog post, and video without repeating paid calls.

the study answers four questions:

1. what does amazon ergo cost per passed task out of the box versus with prompt, retrieval, and retry tuning?
2. which context and retry policies improve pass rate without hiding their token cost?
3. how do context size and evidence position change results?
4. which heuristics and samples are strong enough to teach other developer teams?

## task sources

use active local projects as read-only task sources. all task execution happens in scratch clones. the source repositories are not modified.

| project                            | stack                               | check evidence                                                                                                                             | candidate tasks |
| ---------------------------------- | ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | --------------: |
| `chasko-labs/reinvent26-planner`   | python, pytest                      | `python3 -m pytest -q`: 188 passed in 3.60s at head `436e19f`                                                                              |               4 |
| `chasko-labs/bryan-chasko-com`     | typescript, hugo, biome, node tests | targeted biome, registry, and node checks pass at head; full `npm run check` is already broken by 60 biome errors, so it is not a verifier |               4 |
| `chasko-labs/cloudcroft-disc-golf` | rust, python, typescript            | rust and python test targets exist; commands must be proven in scratch clones before use                                                   |               4 |

these projects cover python, typescript, rust, web content, data transforms, cli behavior, and pure math. the ec2 harness, lambda harness, and moodle extension are excluded.

## candidate tasks

base and reference shas are starting points. every task still has to pass the qualification gate.

| task id                 | source               | base           | reference    | verifier                                                                                                                            |
| ----------------------- | -------------------- | -------------- | ------------ | ----------------------------------------------------------------------------------------------------------------------------------- |
| `py-shortlist-type`     | reinvent26-planner   | `20cfd3f`      | `d264fa5`    | `python3 -m pytest -q tests/test_cache.py::test_type_keeps_only_that_format`                                                        |
| `py-catalog-fallback`   | reinvent26-planner   | `426f65d`      | `804e837`    | `python3 -m pytest -q tests/test_fill.py::test_resolve_catalog_path_prefers_catalog_json`                                           |
| `py-near-venue-gap`     | reinvent26-planner   | `4a2565b`      | `ed0d921`    | `python3 -m pytest -q tests/test_mapper.py::test_venue_gap_compatibility` plus a default-value assertion in the fixture             |
| `py-daymaps-label`      | reinvent26-planner   | `629f852`      | `4a2565b`    | `python3 -m pytest -q tests/test_daymaps.py::test_single_venue_dot_label_collapses_to_count` plus a branch assertion in the fixture |
| `ts-editorial-format`   | bryan-chasko-com     | `985d4d1221e2` | `0aaeeffb`   | `npx biome check data/reinvent26/editorial.json`                                                                                    |
| `ts-s3-prefix`          | bryan-chasko-com     | `96bd229e4468` | `0e6bc297`   | `npm run check:registry`                                                                                                            |
| `ts-writing-auth`       | bryan-chasko-com     | `517acaa4d5df` | `cacd396b`   | `node --test tests/writing-data-auth/handler.test.mjs`                                                                              |
| `ts-week-json`          | bryan-chasko-com     | `fb3e889a86d1` | `cf5b5984`   | `npx biome check data/reinvent26/week.json`                                                                                         |
| `mixed-plays-like`      | cloudcroft-disc-golf | `899cc22`      | task fixture | `cargo test -p plays-like`                                                                                                          |
| `mixed-scorecard-range` | cloudcroft-disc-golf | `899cc22`      | task fixture | `cargo test -p scorecard`                                                                                                           |
| `mixed-hole-math`       | cloudcroft-disc-golf | `899cc22`      | task fixture | `python3 -m pytest dataset/scripts/tests/test_build_holes.py::test_plays_like_branches -q`                                          |
| `mixed-survey-parse`    | cloudcroft-disc-golf | `899cc22`      | task fixture | `python3 -m pytest dataset/scripts/tests/test_validate_survey.py::test_parse_note_variants -q`                                      |

tasks marked "task fixture" need a reference patch and, where noted, a test patch written in the fixture. the source repository stays read-only. the test patch is applied only in scratch clones.

## split

- development: `py-shortlist-type`, `py-catalog-fallback`, `ts-s3-prefix`, `ts-writing-auth`, `mixed-plays-like`, `mixed-survey-parse`.
- held-out: `py-near-venue-gap`, `py-daymaps-label`, `ts-editorial-format`, `ts-week-json`, `mixed-scorecard-range`, `mixed-hole-math`.

held-out tasks are not used for prompt, retrieval, or retry tuning. they run once after the policy is frozen.

## qualification gate

no paid call happens until all 12 tasks pass this gate in scratch clones:

1. check out the base sha and apply the fixture test patch if one exists.
2. run the verifier. it must fail.
3. apply the reference patch and run the verifier. it must pass.
4. run the verifier a second time at the reference. the result must be identical.
5. confirm the verifier needs no network and writes only inside the scratch clone or a temp directory.
6. record the base sha, reference sha, test patch hash, verifier command, and protected paths in the task manifest.

a task that fails any step is excluded and reported. the manifest has exactly 6 development and 6 held-out tasks, so any exclusion stops the paid study. no task is substituted after the manifest is frozen.

## arms

both arms use `us.amazon.ergo-1.0`, the same task snapshot, the same verifier, the same sampling, and explicit `maxTokens=8192`.

| arm        | prompt                        | context                                        |                       attempts | purpose                                |
| ---------- | ----------------------------- | ---------------------------------------------- | -----------------------------: | -------------------------------------- |
| out-of-box | fixed baseline system prompt  | task prompt only                               |                              1 | measure the base developer experience  |
| tailored   | prompt-optimized instructions | best development retrieval arm and context cap | retry policy from experiment 4 | measure the tuned developer experience |

arm order is randomized per task with seed 42. the model, region, sampling, and verifier stay identical between arms. the tailored arm is frozen before held-out runs.

a call is one model invocation. an attempt is a verifier cycle. the 20-call figure is a hard cap per task-arm-repetition, not a prediction of actual usage. out-of-box gets one attempt. tailored may use up to three attempts within the same 20-call cap. the repair experiment uses one model call per attempt. reaching the cap fails the task and records the row.

## experiment matrix

estimates use $1.10 per million input tokens and $3.30 per million output tokens. they are planning estimates, not measured usage. paired-row call estimates use the 20-call cap, so those costs are upper bounds.

| experiment                           | design                                                      | calls | input tokens | output tokens | estimated cost |
| ------------------------------------ | ----------------------------------------------------------- | ----: | -----------: | ------------: | -------------: |
| development paired comparison        | 6 tasks x 2 arms x 3 repetitions x 20 calls                 |   720 |        7.20m |         0.72m |         $10.30 |
| context and retrieval ablation       | 6 tasks x 5 arms x 3 repetitions at 20k input and 3k output |    90 |        1.80m |         0.27m |          $2.87 |
| long-context practicality            | 4 calls each at 100k, 250k, 500k, and 1m input, 8k output   |    16 |        7.40m |        0.128m |          $8.56 |
| reasoning and repair                 | 6 tasks x 3 attempts at 30k input and 5k output             |    18 |        0.54m |         0.09m |          $0.89 |
| held-out confirmation                | 6 tasks x 2 arms x 3 repetitions x 20 calls                 |   720 |        7.20m |         0.72m |         $10.30 |
| policy simulation and recipe dry run | offline                                                     |     0 |            0 |             0 |          $0.00 |
| total                                |                                                             | 1,564 |       24.14m |        1.928m |         $32.92 |

budget:

| item                                   |  amount |
| -------------------------------------- | ------: |
| planned experiments                    |  $32.92 |
| replication and failure reruns, capped |  $30.00 |
| unallocated contingency                |  $37.08 |
| hard ceiling                           | $100.00 |

the reserve is for predeclared reruns of failed or blocked rows. it is not for new tasks, new prompts, or extra repetitions.

## run-once protocol

### before any paid call

1. complete the qualification gate for all 12 tasks.
2. freeze the task manifest, prompts, context hashes, model ids, sampling, output cap, retry policy, and budget.
3. verify bedrock access with `aws bedrock list-inference-profiles --profile jitsi-video-hosting --region us-west-2`. stop on expired sso.
4. verify the pinned embedding model, ffmpeg, playwright, and terminal-capture tools if the vector arm or video capture needs them.
5. dry-run every command. confirm writes go only to `runs/`, scratch clones, and temp directories.
6. rehearse result-row writing, chart generation, redaction, and teardown with fixture data.
7. record the ergo repo sha, task manifest hash, environment, and tool versions in the run manifest.

### during the run

- append to logs. leave prior rows unchanged.
- checkpoint after each task and arm.
- on a driver failure, resume the same study from the last complete row.
- put new ideas in a follow-up log. keep prompts, tasks, and policies frozen through the run.
- check the budget guard before every call.
- stop on credential or access failures. keep the pinned model `us.amazon.ergo-1.0` for the run.

### before teardown

1. verify every planned row is present or explicitly blocked.
2. reconcile input tokens, output tokens, latency, and cost with the rows.
3. verify no protected file changed.
4. generate charts, heuristic cards, samples, and storyboards from the rows.
5. verify the artifact hashes and the redaction report.

### teardown

- delete the sagemaker endpoint, endpoint configuration, and model if any exist, then poll until not found.
- terminate ec2 instances if any exist, poll until `terminated`, and confirm volume deletion.
- run `list-endpoints` and `describe-instances` as a post-check.
- delete model artifacts from s3 if the goal is zero ongoing storage cost. otherwise record the remaining storage cost.

## artifacts

all artifacts stay under gitignored `runs/<run-id>/` until reviewed. the build lead owns `results.jsonl` and `ledger.json`; analysis agents read them and write separate outputs.

```text
runs/<run-id>/
  manifest.json           run config, git shas, tool versions, task manifest hash
  tasks.jsonl             frozen task records and splits
  results.jsonl           one row per attempt
  ledger.json             token and cost totals by arm and task
  traces/<task>/<arm>.jsonl
  heuristics.jsonl        heuristic cards with evidence links
  samples/<sample-id>/    sanitized excerpts, diffs, verifier logs, narration
  charts/*.svg            generated figures
  charts/*.json           chart source rows and hashes
  storyboard.json         blog and video scenes tied to evidence
  redactions.json         removed fields and approval state
  follow-ups.jsonl        ideas deferred until after the run
```

### result row

each attempt records:

```json
{
  "schema_version": 1,
  "run_id": "<id>",
  "task_id": "<id>",
  "source_repo": "<path>",
  "base_sha": "<sha>",
  "arm": "out-of-box",
  "repetition": 1,
  "model_id": "us.amazon.ergo-1.0",
  "context_sha256": "<sha256>",
  "prompt_sha256": "<sha256>",
  "started_at": "<iso8601>",
  "wall_s": 0.0,
  "calls": 1,
  "input_tokens": 0,
  "output_tokens": 0,
  "cost_usd": 0.0,
  "verify_exit": 0,
  "passed": true,
  "protected_changed": [],
  "error": null
}
```

## heuristics and samples

a heuristic is a reusable rule with evidence, not a slogan.

```json
{
  "heuristic_id": "retry-after-verifier-failure",
  "statement": "retry only when the verifier output identifies a correctable defect",
  "scope": "coding tasks with deterministic verifiers",
  "evidence_rows": ["<run-id>:<task-id>:<arm>"],
  "counterexamples": [],
  "confidence": "medium",
  "content_safe": false
}
```

a sample is a compact teaching unit.

```json
{
  "sample_id": "<id>",
  "task_id": "<id>",
  "arm": "tailored",
  "input_summary": "<short description>",
  "output_excerpt": "<sanitized excerpt>",
  "diff_path": "<path>",
  "verifier_log": "<path>",
  "calls": 1,
  "input_tokens": 0,
  "output_tokens": 0,
  "cost_usd": 0.0,
  "wall_s": 0.0,
  "why_it_matters": "<one sentence>",
  "redactions": [],
  "public_approval": false
}
```

`content_safe` and `public_approval` stay false until the excerpt is reviewed. source repositories are private. public blog or video use requires explicit approval and a redaction pass.

## visualization and content pipeline

generate figures from result rows, not by hand. the dispatch and writing workflow is in [ergo-dispatch-plan.md](ergo-dispatch-plan.md). the outline and visual todos are in [ergo-blog-plan.md](ergo-blog-plan.md).

| artifact                      | source                            | purpose                                |
| ----------------------------- | --------------------------------- | -------------------------------------- |
| pass rate by arm              | `results.jsonl`                   | show quality difference                |
| cost per passed task          | `results.jsonl` and `ledger.json` | show the economic difference           |
| calls and tokens per task     | `results.jsonl`                   | show agent-loop overhead               |
| latency distribution          | `results.jsonl`                   | show p50 and p95 behavior              |
| context size versus pass rate | long-context rows                 | show useful context range              |
| retry funnel                  | repair rows                       | show where retries help or waste money |
| failure taxonomy              | heuristic cards                   | show what to fix next                  |
| cost ledger                   | `ledger.json`                     | reconcile every dollar                 |

planned implementation:

- `scripts/build_study_figures.py` writes svg with the standard library and a json sidecar containing source hashes. no new runtime dependency.
- the existing `writing-private` pillow and webp pipeline can convert approved figures for the blog. each image keeps its sidecar and source hash.
- the existing playwright video pattern records webm and transcodes to h264 mp4 with ffmpeg. terminal text uses `tmux capture-pane` or `script`.
- the existing transcription recipe extracts frames and transcripts for video narration.
- `storyboard.json` maps each scene to a chart, sample, heuristic, and result row. `blog-outline.md` and `video-script.md` are generated from it.
- every claim in the outline or script links to a result row or heuristic card. unsupported claims are removed.

## out-of-box versus tailored cost

report paired per-task outcomes, not averages across different task sets.

| metric                 | out-of-box | tailored |    delta |
| ---------------------- | ---------: | -------: | -------: |
| pass at 1              |   measured | measured | measured |
| pass at 3              |   measured | measured | measured |
| calls per task         |   measured | measured | measured |
| input tokens per task  |   measured | measured | measured |
| output tokens per task |   measured | measured | measured |
| p50 and p95 latency    |   measured | measured | measured |
| cost per attempt       |   measured | measured | measured |
| cost per passed task   |   measured | measured | measured |
| human review minutes   |   measured | measured | measured |
| regressions            |   measured | measured | measured |

formulas:

```text
cost_per_passed = total_arm_cost / passed_tasks
savings_per_passed = baseline_cost_per_passed - tailored_cost_per_passed
savings_fraction = savings_per_passed / baseline_cost_per_passed
monthly_savings = tasks_per_month * savings_per_passed - fixed_monthly_cost
break_even_tasks = one_time_setup_cost / savings_per_passed
```

one-time costs are task qualification, prompt work, retrieval setup, and content preparation. recurring costs are bedrock tokens, optional hosting, and storage. tailored context can increase input tokens while reducing retries. the decision metric is cost per passed task and human review time, not token price alone.

use a paired bootstrap by task with 10,000 resamples and seed 42 for the cost and pass-rate deltas. report exact counts and intervals. limit claims to these projects and task types.

## acceptance

- all 12 tasks pass qualification before paid calls.
- every planned row is present or explicitly blocked.
- the cost ledger reconciles with the rows.
- no protected file changes and no unresolved driver errors.
- charts, heuristic cards, samples, and storyboards are generated from the rows.
- redactions are complete and public approval is false until reviewed.
- compute teardown is verified.
- the projections doc separates measured values from assumptions.

## not in scope

- gpu hosting, weight downloads, training, or fine-tuning.
- non-ergo models.
- coding-harness integration.
- mid-run task, prompt, or policy changes.
- public blog or video publication without approval and redaction.
- broad claims from 12 tasks across three projects.
