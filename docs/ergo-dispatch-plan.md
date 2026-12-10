# ergo dispatch plan

story told in [readme](../README.md). numbers and plans in this file feed the readme sections.

status: proposed
date: 2026-12-02
owner: ergo-lab

## purpose

run the study and write the blog without duplicate work, shared-file conflicts, or unsupported claims. this plan assigns each stage to an agent, an owned file set, a check, and a stop condition. it does not create visual assets.

the study protocol is in [ergo-study-protocol.md](ergo-study-protocol.md). the blog outline is in [ergo-blog-plan.md](ergo-blog-plan.md).

## dispatch rules

- one owner per file. never two writers on one file.
- parallel work uses separate worktrees or scratch clones and separate output directories.
- the build lead owns the run manifest, budget ledger, merges, and final response.
- every dispatch carries a hard time cap and a stop condition.
- every report gives evidence: command and exit code, test name, or file and line. a claim without evidence is not done.
- a denied call is a harness issue. record it in the inbox and take another path. never route around it.
- two failed tries change the approach. a third failure writes a continuity note and reports the command.
- no visual rendering in this plan. the art director writes scene sheets and visual todos only.
- aws account: jitsi (170473530355). every aws cli call uses `--profile jitsi-video-hosting --region us-west-2` literally. no exported credentials.

## brief and report contract

every dispatch pastes these seven fields verbatim:

```text
objective:
scope boundary:
input paths:
tool guidance:
output schema:
limit:
stop condition:
```

reports use this schema:

```text
status: done, blocked, or progress
claims: each with command and exit code, test name, or file and line
not_done:
evidence:
next_action:
```

## fleets and backgrounding

| stage                | fleet                               | mode                                      | reason                                                |
| -------------------- | ----------------------------------- | ----------------------------------------- | ----------------------------------------------------- |
| task mining          | 3 `core/scout-repo` agents          | parallel, read-only                       | independent project histories                         |
| qualification        | 3 `core/build-part` agents          | parallel background jobs, one per project | independent scratch clones and verifiers              |
| freeze and preflight | build lead                          | foreground                                | one manifest, one budget, one access check            |
| live run             | build lead only                     | one supervised process                    | one budget guard, one ledger, deterministic arm order |
| analysis             | 3 `core/build-part` agents          | parallel background jobs                  | separate metrics, figures, and evidence outputs       |
| writing              | copy and art director               | parallel after evidence freeze            | text and visual todos are independent                 |
| review               | fact, style, and `core/review-diff` | parallel where inputs are frozen          | independent checks                                    |

background only idempotent offline work: qualification, tests, figure generation, and transcription. each job writes a log and a pid under `runs/<run-id>/logs/`. poll with `kill -0 <pid>` and read the log. assign exactly one writer to each file.

the paid run is not a fleet. it is one supervised process with the budget guard, append-only rows, and checkpoints. if it runs in the background, the same single-process and pid rules apply. a second paid process is never started to speed it up.

## git as a group

- the build lead creates the integration branch `agent/<yyyymmdd>-<slug>`.
- each parallel build-part gets its own worktree and branch named `<integration>-<part>`. it commits only its owned files, runs the formatter first, and never uses `--no-verify`.
- the build lead merges part branches into the integration branch, resolves conflicts, runs `./bin/check`, dispatches `core/review-diff`, pushes, opens the pr, and merges with `~/.kiro/bin/merge-reviewed`.
- merge order follows the dependency chain: qualification shards, then the frozen manifest, then the live run, then analysis shards, then writing.
- the live run uses the integration branch sha recorded in the run manifest. code does not change during the run. artifacts stay in gitignored `runs/`.
- the blog draft lives in the writing repo on its own branch and worktree. the evidence pack is read-only input. the writing pr is separate from the ergo pr.
- no force push, `reset --hard`, `clean -f`, or `branch -D`. work the agent did not make is left alone. replaced artifacts the agent created are deleted and recorded in `STATUS.md`.

## readiness

done:

- task sources and candidate tasks.
- study protocol, experiment plan, cost projections, dispatch plan, and blog plan.
- budget ceiling and visual-todo policy.

not done:

- qualification of all 12 tasks.
- fixture manifests, analysis scripts, chart generator, and redaction checks.
- bedrock preflight and a frozen run manifest.
- live calls, analysis, drafting, or publication.

the next action is offline qualification. paid calls wait until every task passes and the manifest is frozen.

## stages

| stage         | owner                                       | input                              | output                                            | gate                                     |
| ------------- | ------------------------------------------- | ---------------------------------- | ------------------------------------------------- | ---------------------------------------- |
| task mining   | 3 `core/scout-repo` agents, one per project | source repos and git history       | candidate task table with base and reference shas | every candidate has a verifier           |
| qualification | 3 `core/build-part` agents, one per project | candidate table and scratch clones | qualified task manifests and fail/pass logs       | all 12 pass base-fail and reference-pass |
| freeze        | build lead                                  | qualified manifests                | frozen `evals/study/tasks.jsonl` and run manifest | hashes recorded, no substitutions        |
| preflight     | build lead, `ops/check-host` if needed      | frozen manifest and budget         | access, tool, and budget checks                   | bedrock access and tools pass            |
| live run      | build lead, single writer                   | frozen manifest                    | `runs/<run-id>/results.jsonl` and checkpoints     | every planned row present or blocked     |
| metrics       | `core/build-part`                           | result rows and `ledger.json`      | `metrics.json`                                    | totals reconcile                         |
| figures       | `core/build-part`                           | result rows and ledger             | `charts/*.svg` and sidecars                       | every figure has source hashes           |
| evidence      | `core/build-part`                           | traces and verifier logs           | `heuristics.jsonl`, `samples/`, `storyboard.json` | every claim links to a row               |
| blog draft    | copy agent                                  | evidence pack and blog plan        | draft in the writing repo                         | voice, code, and caption checks pass     |
| fact review   | `core/scout-repo` or semantic reviewer      | draft and evidence pack            | claim-by-claim findings                           | every claim has evidence                 |
| visual plan   | art director                                | approved outline                   | scene sheets and visual todos                     | no image files created                   |
| final review  | `core/review-diff`                          | branch, base sha, acceptance check | pass or fail with evidence                        | pass before merge                        |
| publish check | display checker                             | published preview                  | per-surface pass/fail list                        | text, figures, and links render          |

## parallel qualification

run three `core/build-part` agents in parallel, one per project. each owns a scratch clone and one manifest shard.

| shard      | project                            | owned output                     | check                                                                  |
| ---------- | ---------------------------------- | -------------------------------- | ---------------------------------------------------------------------- |
| python     | `chasko-labs/reinvent26-planner`   | `runs/qualification/python/`     | pytest verifiers fail at base and pass at reference                    |
| typescript | `chasko-labs/bryan-chasko-com`     | `runs/qualification/typescript/` | biome, registry, and node verifiers fail at base and pass at reference |
| mixed      | `chasko-labs/cloudcroft-disc-golf` | `runs/qualification/mixed/`      | rust and python verifiers fail at base and pass at reference           |

the build lead merges the three shards into `evals/study/tasks.jsonl`. a shard that cannot qualify its four tasks stops the paid study. the build lead does not substitute a task after the freeze.

## live run ownership

the build lead is the only writer to `results.jsonl` and `ledger.json`. this keeps the budget guard and arm order deterministic. parallel subagents read live results and leave writes to the build lead. the metrics agent reads both files and writes only `metrics.json`.

checkpoints are append-only. a failed driver resumes from the last complete row. a failed task records a row and continues. a credential or access failure stops the run.

## analysis ownership

run three `core/build-part` agents in parallel after the live run. each owns a separate output directory.

| owner    | owned files                                                                                 | input                          | output                                                    |
| -------- | ------------------------------------------------------------------------------------------- | ------------------------------ | --------------------------------------------------------- |
| metrics  | `scripts/analyze_study.py`, `runs/<run-id>/metrics.json`                                    | result rows and `ledger.json`  | paired metrics, cost per passed task, bootstrap intervals |
| figures  | `scripts/build_study_figures.py`, `runs/<run-id>/charts/`                                   | metrics and result rows        | svg figures and json sidecars                             |
| evidence | `runs/<run-id>/heuristics.jsonl`, `runs/<run-id>/samples/`, `runs/<run-id>/storyboard.json` | traces, verifier logs, metrics | heuristic cards, sanitized samples, blog and video scenes |

the build lead reviews the three outputs and resolves conflicts. raw result rows are immutable.

## writing ownership

the writing roster follows `WRITING.md` and `BRAND.md` from the writing workspace.

| role          | owner                                                          | delivers                                       | never                              |
| ------------- | -------------------------------------------------------------- | ---------------------------------------------- | ---------------------------------- |
| copy          | `poltergeist-voss-chasko-author` or a `core/build-part` writer | draft, captions, alt text, figure placement    | images or unverified claims        |
| art director  | `poltergeist-harald-core-anchor`                               | scene sheets and visual todos in the post plan | rendering or compositing           |
| critic        | `ghost-stratia-ux-research`                                    | full-resolution review of any later visual     | softening a fail                   |
| compositor    | `ghost-hcom-python-coder`                                      | later figure assembly and sidecars             | changing scene content or captions |
| display check | `ghost-liora-headless-verifier`                                | preview pass/fail per figure and link          | content edits                      |

this study stops at scene sheets and visual todos. no render, composite, or motion stage is dispatched.

## blog handoff

the author receives:

- `docs/ergo-blog-plan.md`.
- `runs/<run-id>/metrics.json` and `ledger.json`.
- `runs/<run-id>/heuristics.jsonl` and `samples/`.
- `runs/<run-id>/charts/` and sidecars.
- the source register with public urls and file-line evidence.

the draft must pass these checks before review:

- headings alone tell the argument.
- every number matches one source row.
- every code block is verbatim, five lines or fewer, with a bold figure title and a `Notice:` line.
- a reader who skips code still follows the argument.
- no private project names, account ids, secrets, or private paths.
- every visual todo has a one-sentence caption and alt text that states what the visual proves.
- the ending gives the reader one concrete next step.

## gates

| gate                  | condition                                               | failure action                                 |
| --------------------- | ------------------------------------------------------- | ---------------------------------------------- |
| g0 task qualification | all 12 tasks fail at base and pass at reference twice   | stop the paid study                            |
| g1 freeze             | manifest, prompts, configs, and budget hashes recorded  | hold live calls until every freeze hash passes |
| g2 live run           | every planned row present or blocked, ledger reconciles | resume from checkpoint or stop                 |
| g3 analysis           | metrics, figures, and evidence agree                    | rebuild from raw rows                          |
| g4 draft              | voice, code, and fact checks pass                       | one correction pass, then block                |
| g5 final review       | `core/review-diff` returns pass                         | one correction pass, then block                |
| g6 publish            | preview renders on the target surface                   | hold publication                               |

## stop conditions

- bedrock access or sso fails.
- a task cannot be qualified.
- the budget guard would be exceeded.
- a driver fails twice with the same cause.
- a required tool is missing and cannot be installed without changing the study.
- a visual would require private code or an unapproved excerpt.

## not in scope

- rendering, compositing, or motion for visuals.
- public blog or video publication without approval.
- live calls before qualification and freeze.
- non-ergo models or coding-harness integration.
