# status

## 2026-12-10 backlog closeout

- public guide: https://github.com/BryanChasko/ergo-guide is public with no private history. its check passes 74 tests, `scripts/check_public.py` reports 0 findings, and gitleaks finds no leaks. dependabot pr 1 and sync prs 2 and 3 are merged.
- blog: chasko-labs/writing-private#237 is merged at d016e65. the draft keeps the blocked qualification study separate from later agent runs. its three image urls and two public guide links return 200.
- branches: 25 merged agent branches are pruned. probe branches `agent/20261210-nova-act-measured` and `agent/20261210-probe-docs` remain because they have no merged pr; their content is already in main. a closed figure-pr branch from another session and open prs 67 and 69 are left for their authors.

## 2026-12-10 public guide link

- public copy is live at https://github.com/BryanChasko/ergo-guide with no private history. the readme and 74 tests pass there; the public scan reports 0 findings and gitleaks reports no leaks. the working repo stays private. poll links use the public guide, not the private `runs/` tree.

## 2026-12-10 public-readiness pass

- sanitized run logs and tracked docs: aws account ids, ec2 instance ids, and private host names are replaced; the log check now also rejects profanity. no profanity or live secret was found. the only gitleaks history finding is the fake aws key in an old test fixture, removed from the working tree.
- public export: `scripts/export_public.py` writes a copy with no private git history, with call and task rows but no task prompts, tool transcripts, worktree paths, or project-specific artifacts. `scripts/check_public.py` and gitleaks both pass on the export, and its ledger matches the working ledger (635 calls, 41 tasks, $5.4313).
- readme now starts with the hosting bill and agent loop, states the monthly self-host estimate, and points students to the guide before `runs/README.md`. the run guide maps each published figure to its evidence.
- filler removed: the limits heading and the spending tables drop empty intensifiers, staging prose drops the banned adjective, and the first-person heading is gone.
- the existing private repo cannot be flipped public: its history still carries raw transcripts and the old test fixture. the public link must use the fresh export.

## 2026-12-10 meters go loud on idle

- five meters now shouts idle: amber "$0 at idle" on bedrock and kiro, dim notes on the billed three, foot chatter deleted, every meter carries its rate (bedrock cents a job, kiro dollars a credit, hourly rent, sunk hardware, training hourly).

## 2026-12-10 jargon sweep, figures down to 3

- pulled split, moe, budget, rental, and ladder off the main readme into the staging doc with working-on lists: riddle panel, confusing foot, unexplained chokes, cute rent, missing us dollars. plain sentences keep the moe, budget, and rental-honesty claims on the page. main readme holds agent-loop, jobs, and meters only.
- prose fixed in the same pass: the context-test heading says what the test showed, the three "above" pointers name their referents, "published prices" now names the actual list everywhere, billing states us dollars in the section intro.

## 2026-12-10 staging page for unready figures

- goodbye strip and weight trays move out of the readme into docs/readme-edit-in-progress.md: the strip grid runs small with a glitch-reading wave mark, the trays carry noisy rim rails. the staging page mirrors both sections with working-on lists; a figure returns in the same pr that rewires it. main readme holds 8 public figures, zero requests.

## 2026-12-10 review follow-ups closed

- jobs test reads the ledger now: per-row turns, cost, and finished flag match runs/ledger/tasks.jsonl by run and task, no hardcoded totals. dead chalk chart module and its tests deleted (outputs unreferenced since the restage). rental chart gains its fragment caption.

## 2026-12-10 budget figure replaces token cup

- the last painterly plate is gone: the maxtokens cup is now a code-drawn budget pair (256 chokes 7 of 8 vs 1024 seats the call, containers to scale, fills marked illustrative, outcomes measured). all readme figures are code-drawn, flat, and number-carrying.

## 2026-12-10 nova act run and temperature test

- nova act measured: `runs/nova-act-20261210-r1/` drove a local form through the nova act service with iam auth in us-east-1. 2 of 2 tasks verified from the page text, 40.9 seconds of agent work, about $0.054 at $4.75 per agent hour (aws price list api, service NovaAct). two setup attempts failed before any act call: the sdk https precheck on a local http page, and a missing playwright browser. both are in summary.json.
- nova act dates: research preview 2025-03-31, general availability 2025-12-02, archived in docs/references/official.md (42 sources).
- temperature settled: `runs/ergo-temperature-20261210-r1/` sent 0.2 and 1.0 on both profiles; all 4 were rejected with a ValidationException, and the calls without the field succeeded. readme, field notes, and references updated.
- ledger rebuilt: 635 calls, 14 failed, $5.4313 ($5.377 bedrock, $0.0539 nova act).
- cleanup: the nova act workflow definition ergo-ui-check and the .scratch/novaact-venv virtualenv were deleted after the run.
- github returned http 500 on every pr create from 17:06z to 17:17z. two probe branches pushed while diagnosing it stay on origin for the owner prune lane, since prune-merged only removes branches with a merged pr: agent/20261210-nova-act-measured (an earlier commit of pr 54, already merged with it) and agent/20261210-probe-docs (a docs-only copy of the same change).

## 2026-12-10 recorded-artifact figures

- hero is now a code-drawn split-vs-unsplit panel (3 numbered 220-line shards at 5 turns each vs the whole readme at 24 turns, 0 words) and billing closes with a code-drawn ladder (bedrock cents and kiro credits per use, hourly rent, owned hardware, hyperpod training). both carry measured readme numbers in code, flat full-bleed, no painterly plates. the two-paths hero webp is deleted; the token cup stays until its section gets the same treatment.

## 2026-12-10 strands eval task pack

- landed [strands eval task pack](docs/strands-eval-task-pack.md) from pr 24, opened 2026-12-05: three frozen tasks (audit shard, small code fix with pinned test, forced tool-use judge call) plus shared rules, baselines from the recorded hand-loop runs, and the deliverable back. executor is the ec2 harness team; this repo supplies the pack and records the outcome.
- fixed before any harness run: the code-fix task asked for spent and cap numbers in the `BudgetExceeded` message, which `ergo_lab/fleet.py` already carries, so its test could never fail against the unpatched file. the task now asks for `Budget.remaining()`. the judge task pointed at a prompt appendix that did not exist; the appendix is now in the pack. the docs baseline now reads 6 runs, 14 tasks, $2.0389 from the ledger.

## 2026-12-10 nova act and docs cost figure

- added nova act to the readme: a row in the models-next-to-ergo table and an outside bedrock section in the reference tables. it is a separate aws service in us-east-1 with model id `nova-act-latest`, so the bedrock model index never listed it. two sources archived in docs/references/official.md, count now 41. not tested here.
- corrected the docs fleet figure in README.md and docs/bedrock-fleet-field-notes.md. the old line said 11 runs at $1.3567, but that sum covered only the 9 task rows in runs r1 to r5 and left out the two r1 tasks that have calls and no task row. the ledger gives 6 runs (r1 to r6), 14 tasks, $2.0389 in model calls, and r1 to r5 alone come to 11 tasks at $1.8666. the 2026-12-05 entry below keeps the old figure as written.
- cleanup: local branches agent/20261210-refs-{official,builder-1,builder-2} were deleted with `git branch -d` from a detached checkout of the pr 48 head, which contains all three tips, so no commit was lost.

## 2026-12-10 readme figures

- all 8 image requests are filled: r1 hero and r6 token cup as treated plates in assets/ergo/, r2/r3/r4/r5/r7/r8 drawn in code by scripts/ergo_figures.py with tests, rental chart restaged into the same slate language. the 7 orphaned bench-era files are deleted. r1 and r7 reworked after #46 changed their requests (two-path hero, five meters with idle-free zeros).

## 2026-12-10 references archive

- added docs/references/: 39 published sources (8 official, 31 aws builder center posts) captured by three parallel build-part workers, one file each, merged here. docs/references/README.md holds findings across sources and open conflicts.
- corrected the worker entry for the bedrock model card: knowledge bases and count tokens are listed as not supported.
- readme now carries: cache prices and the measured cache share (82.2% of 12.1 million logged input tokens were cache reads), the reasoning_effort range from the model card (low to max, none rejected), in-region inference not offered, 64-layer attention layout, 400 and 2,200 tokens per second figures, zero data retention, the us$20 million license clause, and palo alto networks security figures.
- field notes: replaced the fixed-effort claim and the line that called cache reads a defect.
- open: temperature (logged rejection vs a community sample) needs a logged run with and without the field.
- cleanup: worktrees ergo-wt-refs-{official,builder-1,builder-2} and .scratch/refs removed. prune-merged deleted agent/20261205-bedrock-fleet-notes (pr 23). local branches agent/20261210-refs-{official,builder-1,builder-2} stay: their one file each landed on main through pr 48, but they had no pr of their own, so prune-merged keeps them and branch -d reports not fully merged. agent/20261205-strands-eval-pack stays: no merged pr, not made in this session.

## 2026-12-10 readme lead and limits

- README opens on the cost and stall contrast instead of the release date. headings state the takeaway (model size vs active size, small tasks finish while unsplit tasks stall, billing units). model facts are one table of decision numbers; general definitions cut.
- every billing section states its unit, idle behavior, and whether its numbers are measured, estimated, or published. the lora recipe is labeled sagemaker hyperpod, which bills while the cluster exists.
- block rules (images, temperature, fixed reasoning, inference profiles, knowledge bases, serverless inference, custom model import, fine-tune cost) live once, in the limits table.

## 2026-12-10 readme limits

- replaced the readme plans list with a limits section that gives a workaround per limit. the planned study, self-hosted smoke, and comparison runs stay in docs/ergo-experiment-plan.md, docs/ergo-study-protocol.md, and docs/agent-toolbox-roadmap.md.

## 2026-12-10 readme guide voice

- README reads as a general guide: the jobs section is now using ergo as a coding agent (agent loop, settings that decide whether a job finishes, a worked sign animation example, other job types, cost and finish rate). removed first-person and team-status wording from tables and prose.

## 2026-12-10 readme for outside readers

- README sections are named for what they hold (meet ergo, a worked example, running ergo, plans and limits, for contributors, reference) instead of part numbers, each with a one-line tagline and image requests for the image team.
- the model facts table became paragraphs. the sign animation work is introduced with the project, the harness loop, the tools, and a turn-by-turn table of the finished goodbye job from its transcript.
- the base model id line now explains the inference profiles. the benchmark line now says this repo measures cost and finish rate instead of rerunning benchmarks.
- removed the promotional credits footnote, the unlisted-models paragraph, the other-providers paragraph, and the retirement column from the active model table. retired amazon models keep their own table.
- bedrock custom model import has its own section with price list api prices and the three limits ergo fails.

## 2026-12-10 committed run logs and ledger

- run logs are now committed. `.gitignore` keeps text under `runs/` (json, jsonl, log, txt, md, patch, sh, py, kv, env) and leaves images, clips, and pid files local. 458 text files, about 5.3 mb.
- added `ergo_lab/runlog.py`: `redact` runs inside every agent and fleet log writer; `check` (in `bin/check`) fails on secrets, unredacted home paths or arn account ids, or a stale ledger; `ledger` writes `runs/ledger/calls.jsonl` and `tasks.jsonl`; `summary` prints per-run cost and cost per done task. tests in `tests/test_runlog.py`.
- scrubbed the existing logs once: 98 files had home paths, no secrets found. a normalized diff against a pre-scrub tar showed no other change. the tar and its extract in `.scratch/` were deleted after the check.
- ledger 2026-12-10: 627 calls (10 failed, all `Argument list too long` from the early harness), $5.377 total, 41 tasks (29 done, 12 blocked). the 13-job figure reproduces from its 8 runs: 187 turns, $0.9018.
- bedrock custom model import pricing checked with the aws price list api (profile `jitsi-video-hosting`, region us-east-1 endpoint, filter us-west-2): $0.05718 per cmu-minute inference, $1.95 per cmu-month storage, no import fee. ergo also fails the import architecture and 128k context limits, not only the 200 gb size limit. readme updated.
- the aws mcp proxy was reported stale by `check-sso-status`; the price list api via the aws cli gave the same data.

## 2026-12-10 readme run paths

- README now names five ways to run ergo (aws serverless on amazon bedrock, kiro subscription, aws self-hosted on ec2 or sagemaker ai, local self-hosted, sagemaker ai lora training) in one table, adds gpu memory headroom per precision, minutes per $100 for each rental, and kiro credit, multiplier, and add-on pricing from kiro.dev/docs/billing. cut the run-log and work-history lines from the intro. title set to the owner's wording. github about line set to the owner's wording.
- not verified: bedrock custom model import pricing; the readme says so.

## 2026-12-09 readme rewrite

- rewrote the README for a first-time reader: open-weight framing first, then what ergo is and the companion models, what we tried and what made jobs finish, ways to run it with measured and estimated costs kept apart, plans, and checks. defined mixture of experts, maxTokens, and the weight precisions where they first appear. dropped the bedrock marketplace line (ergo is not listed there; the roadmap keeps it). replaced the readme from #26 to #41 on main after review: the title framed ergo as a bedrock model, and terms like company bill, rental fallback, and pillar picks went unexplained. kept the rental-hourly chart. left the hero, jobs-turns, monthly-bill, fleet-split, and study charts out of the readme: their labels use the wording the owner flagged (stalled, coding fleets, summaries count zero, 20 jobs a day for what are model calls). the files and scripts/readme_charts.py stay in place; relabeling them is open.
- added a section on the other amazon models (nova pro, lite, micro, titan and nova embeddings), a footnote of every first-party bedrock model with launch and end-of-life dates (checked against aws docs 2026-12-05), and a footnote on promotional credits. no official credit-eligible model list exists; the note says so. nova premier does not appear in the current aws index, so the field notes tie-break model is unconfirmed.
- rewrote the README as a living record (know, tried, want to try, wish we could try) and reordered it decision first: bedrock vs self-host table, measured fleet costs and failure modes, then hosting needs. content kept after review-diff found drops, which were restored. no files created and replaced.

## 2026-12-09 bench-style visuals

- owner review against the bench figure set: the typographic hero and slate charts still read underworked next to the bench world (desert bench hero, clay laptop screen, blueprint kit menu, lamp-room chalkboards). the readme visuals are rebuilt to that bar: hero is a bench-world desert plate from the image lane (laptop screen reading $ ergo-ok, logbook reading 13 jobs and $0.90, finished to a card edge) captioned our first ergo experiment; jobs, monthly, and rental charts are chalkboards in Cabin Sketch (the lamp-room costs language) with insight headlines, direct labels, and footnotes; the fleet diagram is a blueprint wireframe in the kit-menu language. owner wording applied throughout: no sentences or periods in graphics or captions, fragments with middots only, and every cost states its hosting path (bedrock token fees vs self-hosted hourly rental). scripts/readme_charts.py rewritten; hero source plate preserved in the blog-image-pipeline runs area with its finish sidecar. the ergo-wt-benchstyle worktree was removed and local branch agent/20261209-benchstyle pruned before merge; the remote branch stays for the owner prune lane.

## 2026-12-09 designed charts

- owner review: deleting the decorative plates left bare charts, and bare charts are not the best work either. the readme visuals are rebuilt as designed graphics drawn in code from the same log rows: a typographic hero (13 jobs, 187 turns, $0.90, 7 of 13 finished), insight-headed charts with direct labels and source footnotes (chunking is the whole game; idle bills $0; renting bills by the hour), and a fleet-split diagram (ergo takes text jobs, nova takes picture jobs, verifier tests pass or fail, humans approve, one shared budget). scripts/readme_charts.py rewritten to the design system; tests cover all five outputs, determinism, sizes, and the stalled-row amber. captions under charts now only point at sources. the ergo-wt-designed worktree was removed and local branch agent/20261209-designed pruned before merge; the remote branch stays for the owner prune lane.

## 2026-12-09 charts, not decoration

- owner review: the seven workshop art plates in the readme communicated nothing about amazon ergo and their captions were slop. all seven deleted from assets/ergo/ (hero gate, verifier conveyor, loop stations, three paths, context lanes, source register, five steps) with their readme blocks. kept visuals are code-drawn charts of numbers already in this readme: the three study charts (budget bar, empty long-context chart, fine-tuning timeline) with plain factual captions, plus three new charts from the readme's own log rows (scripts/readme_charts.py: turns and cost per job shape, monthly bills, hourly rental and two-hour smokes). every caption now states its source rows. tests cover chart determinism, size, and the stalled-row amber fill. the ergo-wt-charts worktree was removed and local branch agent/20261209-charts pruned before merge; the remote branch stays for the owner prune lane.

## 2026-12-09 rich plates

- the seven art figures in assets/ergo/ are re-rendered rich painterly workshop plates (same stems, claims, captions, and placements); the flat vector set read cheap next to the muse image lane in owner review. the hero is now the 1000x420 band (1076x496 with margin); the old 1076x638 hero file is deleted. data charts (budget bar, long-context, fine-tuning timeline) are unchanged code-drawn figures. sources and gate: blog-image-pipeline proof/ergo/ pr 80 (compare sheet on white and dark, meter clean, rerun byte-identical). the ergo-wt-rich worktree was removed and local branch agent/20261209-ergo-rich pruned before merge; the remote branch stays for the owner prune lane.

## 2026-12-09 readme figures

- the readme is illustrated top to bottom with the ten finished ergo figures from the blog-image-pipeline proof set (assets/ergo/): hero gate at the title, long-context chart at the facts, context lanes at the per-job recipe, loop stations at the fleet split, three hosting paths at weights rental, fine-tuning cost timeline at training math, verifier gate and five steps at the qualification record, budget bar and source register at plans and logs. insertion only: every measured line, table, and link from the prior readme stands verbatim. figures follow the pipeline standards (wordless plates, code-drawn data charts, one card edge for light and dark surfaces), charted and scored in blog-image-pipeline proof/ergo/ (pr 76). the ergo-wt-readme worktree was removed and local branch agent/20261209-ergo-readme pruned before merge; the remote branch stays for the owner prune lane.

## 2026-12-05 bedrock fleet notes

- added [bedrock ergo fleet field notes](docs/bedrock-fleet-field-notes.md) with measured bedrock behavior and costs: text only on `us.amazon.ergo-1.0` and `global.amazon.ergo-1.0`, image blocks rejected, temperature rejected, forced tool use works, tool calls need `maxTokens` at or above 1024, long code needs 16384 to 32768, sharded audits finish in 5 turns where whole file tasks hit the cap with no output.
- api only performance levers are task shape, output budget, staged context, parallel fleet with one token budget, and a verifier at the tool boundary. weights, sampler, and reasoning setting stay fixed on the hosted endpoint.

## 2026-12-05 workflow w1 stage 4

- gpu `<instance>` was terminated by aws spot reclaim (`Server.SpotInstanceTermination`); the friend candidate gates failed on `InvalidInstanceId` and did not run. no gpu is running for this project.
- merged #21: run_agent retries a turn once on max_tokens (doubles the cap to 32768) and reports `blocked_reason`; context_prompt names `.ergo/` paths. three agent rounds: the first two hit turn caps while reading; staging the exact lines to edit got both done.
- exp1 (one small docs task, 2 runs per arm): out-of-box 4-5 turns, 0.0076-0.0103 usd; tailored with the unnamed context dir 9 turns, about 0.02 usd; tailored after the fix 6-7 turns, 0.0083-0.0095 usd. all six pass the citation check. staging gave no gain on a task this small.
- signs #224: sign_rotation_budget.py, 7 of 115 signs exceed the 90 deg start-to-end budget (learn, sad, start, that, welcome, work, yes).

## 2026-12-04 workflow w1

- runner `runs/workflow-20261204-w1/run.sh`: one ergo fleet per stage, then the stage checks; evidence in that folder.
- stage1 (3 agents in parallel, staged `.ergo/` context): heuristic cards done in 3 turns, context builder hit its 10-turn cap with passing files, joint-range stopped on max_tokens 16384. stage1b retry with the error fed back and 32768 tokens: done in 6 turns.
- stage2: friend end-wrist candidates done in 4 turns. stage3 (no model): exported t25, t35, t45 on the gpu box, captured four-host playback, built sheets. host load average near 30 cut shots per view to 2 to 11.
- merged: ergo #18, #19; signs #222 (joint_range), #223 (friend_candidates).
- fixed: the hook test inherited GIT_DIR during push and set core.bare true on this clone; config restored, test now drops GIT_* vars.

## 2026-12-04 docs fleets

- added docs mode to `ergo_lab/agent.py`: text tasks with writes limited to `write_paths`, a reduced tool set, and a finish that needs one written file. test `test_docs_mode_limits_writes_and_finish`; `./bin/check` 28 passed.
- docs fleets r1 to r5 audited and rewrote the public repo readme (BryanChasko/blender-asl-cheremes-public#17), found 8 third-party signer stills, and wrote docs/ergo-agents.md. 11 agent runs, 1.3567 usd. one whole-readme agent wrote nothing in 24 turns; three 220-line shards finished in 5 turns each. evidence: `runs/ergo-docs-20261204-r*/`, `runs/ergo-docs-20261204-evidence/`.
- friend twist cap was lead work, not ergo: `runs/iteration-20261204/friend-twist/NOTE.md`.
- removed scratch worktrees pub-wt-readme2, pub-wt-readme3, pub-wt-assets, pub-wt-ergodoc and their branches after merging their output into the pr branch.

## 2026-12-04

- live bedrock smoke: `hello friend` to `us.amazon.ergo-1.0` on profile `jitsi-video-hosting`, region `us-west-2`, exited 0. response `Hello! How can I help you today?`, 68 input tokens, 67 output tokens, 841 ms, estimated 0.00029590 usd. request and response are under `runs/ergo-hello-friend-20261204/`.
- shared gpu lease: `<instance>`, g6.4xlarge one-time spot in us-west-2b, account `<account>`, started after the existing stopped box had no spot capacity. recorded in `~/.local/state/kiro-core/known-gpu.list` and `run-gpu:lease:<instance>`. stop and verify in the same run.
- parallel ergo api workers produced the hello layout patch and the friend ASLLVD mapping patch. offline tests pass before integration.

- created private repository `BryanChasko/ergo`. planning prs are merged; offline qualification is complete, and the paid study is blocked.
- offline qualification run `qualification-20261202` qualified 10 of 12 tasks. python qualified 4 of 4, mixed qualified 4 of 4, and typescript qualified 2 of 4. the shard manifests and `runs/qualification-20261202/summary.json` hold the evidence. no study manifest is frozen.
- removed the generated scratch clones and npm/cargo caches after qualification. retained the manifests, patch files, hashes, and verifier logs under `runs/qualification-20261202/`.
- qualification blockers: `ts-s3-prefix` runs `npm run check:registry` at base with exit 0 and `registry-drift: clean`; `ts-week-json` runs `npx biome check data/reinvent26/week.json` at base with exit 0 and `Checked 1 file in 14ms. No fixes applied.` both fail the required base-fail gate.
- the four mixed reference patches are authored scratch fixtures, not upstream fixes. the `mixed-scorecard-range` hole-number rule is fixture-defined and needs product review before reuse.
- scope is amazon ergo only. removed the non-ergo model arms, the ec2 and lambda harness tracks, and the moodle maintenance pilot. other projects own the coding harnesses.
- deleted `docs/moodle-agent-pilot.md`. it was created in this repository and is no longer in scope.
- verified `amazon-ergo` in `kiro-cli chat --list-models --format json`: 1,048,576-token context in the model card, 1.2x credit multiplier in kiro.
- added a standard-library probe, offline tests, pre-push check, and the evaluation manifest in `evals/tasks.json`.
- `python3 -m ergo_lab smoke` exited 0 in 10.975 seconds. stdout was `ergo-ok`; the command used `--trust-tools=` and granted no tools.
- fixed `bin/install-hooks` after it followed global `core.hooksPath` and overwrote the host pre-push hook. it now installs only under the repository common git directory. the regression test fails against the old installer and passes against the fix. the restored host hook checksum stayed `9bbe8c5ee7183148386439b6f636ddebce3edff0c03192157e65eaa35f836f04`.
- `docs/agent-toolbox-roadmap.md` now covers the hosted bedrock baseline, open-weight hosting options, retrieval, runtime, compute profiles, and phase gates.
- `docs/rag-eval-plan.md` now covers the fixture hello world, the open-weight hosting smoke, and the logged-task controlled matrix.
- open weights are the first milestone after the hosted fixture hello world. preflight a sagemaker ai live endpoint with lmi and vllm first, then fall back to a bounded ec2 smoke. self-hosting is one option, not the goal.
- bedrock custom model import is ruled out for the current artifact: the text-model limit is 200 gb and mxfp4 is 626 gb. ergo is not in the current bedrock marketplace compatibility table.
- added [cost and usage projections](docs/cost-and-usage-projections.md): bedrock developer usage patterns, agent-loop examples, hosting and training scenarios, duration expectations, the training procedure, and zero-compute teardown. all figures are scenarios, not measured usage or a training recipe.
- added [ergo study protocol](docs/ergo-study-protocol.md): 12 candidate tasks across python, typescript, and rust projects, a base-fail/reference-pass qualification gate, paired out-of-box and tailored arms, run-once capture, generated charts, heuristic cards, samples, and blog/video storyboards. planned model spend is 32.92 dollars with a 100-dollar ceiling.
- added [ergo dispatch plan](docs/ergo-dispatch-plan.md): three parallel qualification shards, a single-writer live run, three analysis shards, writing and review roles, and explicit gates. added [ergo blog plan](docs/ergo-blog-plan.md): a claim-led outline, code-to-prose rules, and one visual todo per header. no visual assets are created.
- verified the official sagemaker hyperpod sft lora recipe: 4 `ml.p6-b200.48xlarge` nodes, 32 b200 gpus, bf16 weights, a 16,384-token sequence, and 2 epochs. at about 524.09 dollars per hour, it is outside the study budget. the serverless sequence-length table does not list ergo, so serverless customization is unverified.
- no amazon ergo weights have been downloaded or served. bedrock access, sagemaker instance fit, and ec2 gpu capacity are unverified.

## next

1. resolve the two typescript qualification inputs and run a new offline qualification gate. the live study stays blocked until all 12 tasks pass; no task manifest is frozen.
2. implement phase 1: the offline fixture pipeline with tiny seed/reference/verifier fixtures, corpus, retrieval, context artifacts, prompt builder, output parser, verifier adapter, result rows, and report.
3. implement phase 2: the bedrock client, dry run, and hosted fixture hello world. preflight with `--profile jitsi-video-hosting --region us-west-2`; stop on expired sso.
4. implement phase 3: the open-weight hosting smoke. preflight sagemaker ai with lmi and vllm on `ml.p5en.48xlarge` first, then ec2 `p5e.48xlarge` with vllm or sglang. use the same fixtures and context hashes, record startup and serving metrics and cost, and delete the endpoint and endpoint configuration or terminate the instance in the same run. a live endpoint bills while `InService`, even when idle. planning rates for a 2-hour smoke are $145.59 on sagemaker and $126.59 on ec2, plus storage and token charges.
5. implement phase 4: logged tasks with pinned snapshots and verifiers, comparing bedrock and the selected open-weight endpoint on identical context artifacts.
6. keep the december 17 ember workshop meta-only. use ergo for preparation and checks, not image judging.

## not done

- no rag implementation, bedrock calls, aws api calls, weight downloads, or open-weight hosting run.
- no non-ergo model evaluation, routing, or fine-tuning.
- no coding-harness integration or edits.
- no changes to the restored global hook, `meta-ember-make-my-cat`, either coding harness, the moodle extension, or the cloud del norte website.
- no live attendee path, image evaluation, lora training, trainium work, or deployment.
- 2026-12-09 banned-word correction: standalone banned adjective removed from README.md, STATUS.md, docs, evals/tasks.json. the sagemaker service name with hyphen stays untouched. scratch clone /tmp/ergo-fix removed after merge.
- 2026-12-09 banned-word correction round two: last hyphenated form removed from STATUS.md and docs, replaced with live endpoint wording. raw standalone grep over this repo returns zero hits with no exclusion filter. scratch clone /tmp/ergo-fix2 removed after merge.
- 2026-12-09 storytelling presentation pass: readme experiments and fleet architecture rebuilt cookbook-style from fleet logs, closing section answers the opening stall, fleet notes link back to readme. gaps stated plainly: widest fan-out 8 workers, zero 16-worker runs, zero agreement percent. scratch clone /tmp/ergo-story removed after merge.
- 2026-12-09 story debt: 7 of 8 docs still lack readme backlinks, old docs carry do-not lines outside readme. checker in storytelling pipeline/story_check.py reports both under --strict. sweep split into crew follow-up shards.
- 2026-12-09 strict story sweep: 35 do-not lines rewritten positively across docs and contributing, 7 docs gained readme backlinks, generic readme headings retitled with named numbers. checker in storytelling pipeline reports strict zero. generic-headings debt recorded: other docs headings stay as written until audited.
- 2026-12-09 model pillars recorded: titan embeddings, nova embeddings, nova micro, nova pro, nova premier, amazon ergo 1.0 in climb order by job class. pro and amazon ergo 1.0 rows measured, other rows labelled picks with zero measured runs here.
- 2026-12-09 pillar rows measured: titan text embeddings v2 returned 1024-dimension vector in 1.9 seconds cli wall. nova micro us profile classified readme-typo ticket, 25 tokens in 2 out, 1.4 seconds cli wall. nova embeddings: zero models in amazon foundation list for us-west-2 checked 2026-12-09. premier stays pick-only.
- 2026-12-09 opening line fixed: title now carries the stall-versus-shard hook, story paragraph sits before contents, loop-closes back link follows the new title anchor.
- 2026-12-09 opening screen rebuilt: title carries scale and cents-per-job, first paragraph states trillion-parameter scale, ergo job list, nova picture split, titan retrieval split, then logged numbers. stall anecdote stays as evidence, stops carrying the whole intro.
- 2026-12-09 reinvent big picture lines added to facts section: frontier model research launch at reinvent 2026, bedrock pricing, trainium3 speed by amazon measure, trusted united states open-weights framing. sources linked. count now 57.
