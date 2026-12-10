# amazon ergo 1.0: a trillion-parameter coder on amazon bedrock, cents per job

![a lidded stone cube waits beside a timber gate frame, one blank card stopped at the bar](assets/ergo/ergo-model-gate-workbench-1076x496.webp)

_the gate first, the bill second. every number below comes from a run
log, and every source sits in [plans and logs](#plans-and-logs-behind-every-number-above)._

amazon frontier model research built amazon ergo 1.0 at trillion scale: 1.1 trillion parameters, 55 billion working per word across 256 experts, reading room of 1,048,576 tokens. amazon ergo 1.0 writes features, refactors with tests, fixes bugs, generates tests, reviews code, and reads whole repos, traces, logs, and json as text. nova pro judges pictures. titan embeddings rank retrieval text. amazon ergo 1.0 read code, wrote code, ran tests, fixed bugs for us: 13 logged jobs took 187 turns and cost $0.90 in model fees. small jobs finished in 7 to 17 turns for 2 to 9 cents each. whole-file jobs stalled for 24 turns and wrote nothing, shards finished in 5 turns each. numbers below come from our run logs. links point at every log.

contents: [one-line fit](#amazon-ergo-10-fits-in-one-line-11-trillion-parameters-text-only) · [three logged jobs](#three-logged-jobs-pennies-spent-stalls-counted-zero-files-from-blocked-runs) · [finished job cents](#finished-coding-job-2-to-9-cents-on-amazon-bedrock) · [company bill](#company-bill-532-a-month-light-1052-heavy-zero-idle-fees) · [kiro cli](#run-amazon-ergo-10-in-kiro-cli) · [bedrock](#run-amazon-ergo-10-on-amazon-bedrock) · [pictures to nova](#pictures-go-to-nova-text-goes-to-amazon-ergo-10) · [rent gpus](#renting-8-h200-gpus-bills-6330-an-hour) · [training math](#training-amazon-ergo-10-524-an-hour-100-buys-11-minutes) · [known-answer batches](#known-answer-batches-10-of-12-tasks-passed-gates) · [checks](#bincheck-guards-amazon-ergo-10-code-offline) · [plans and logs](#plans-and-logs-behind-every-number-above) · [the loop closes](#the-loop-closes)

## amazon ergo 1.0 fits in one line: 1.1 trillion parameters, text only

amazon ergo 1.0 is a big computer brain for coding. amazon released amazon ergo 1.0 on december 1, 2026. amazon ergo 1.0 reads text. amazon ergo 1.0 writes text, code, and tool calls. amazon ergo 1.0 thinks hard on every job. thinking time counts toward the bill. frontier model research launched amazon ergo 1.0 at aws reinvent 2026, priced on amazon bedrock at $1 per million input tokens and $3 per million output tokens, served on trainium3 at over 400 output tokens per second by amazon measure. amazon framed the launch around fastest, most cost-effective practical work and a trusted united states open-weights alternative.

| fact                  | value                                                                     |
| --------------------- | ------------------------------------------------------------------------- |
| total size            | 1.1 trillion parameters                                                   |
| working size per word | 55 billion parameters                                                     |
| experts inside        | 256 experts, 8 working per word, plus 1 always-on expert                  |
| reading room          | 1,048,576 tokens, about 750,000 plain words                               |
| longest answer        | 128,000 tokens                                                            |
| thinking              | always on, fixed strength                                                 |
| senses                | text only                                                                 |
| release license       | amazon ergo open-weights license, business use allowed under amazon rules |
| knowledge cutoff      | june 2026                                                                 |

sources: [ergo model card](https://huggingface.co/Amazon-FMR/Ergo), [aws ergo page](https://aws.amazon.com/products/ergo/), [kiro model list](https://kiro.dev/docs/models/). launch sources: [reinvent 2026 ceo keynote](https://www.youtube.com/watch?v=Q4zmoZfJdEs), [amazon launch post](https://www.aboutamazon.com/amazon-ergo), [bedrock model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html).

spec figures in the table come from amazon. sections below carry metered rows from our logs.

amazon reports 74.2% on deepswe, 31.5% on frontierswe v2, 46.2% on terminal-bench 4.0. amazon measured those scores. our scores below come from our own run logs.

![an empty chart: four context sizes by three evidence positions, no marks yet](assets/ergo/ergo-long-context-empty-chart-1076x743.webp)

_the reading room above is the advertised maximum. how much of it helps
on a logged job is still unmeasured: four sizes, three evidence positions,
zero plotted points._

## three logged jobs: pennies spent, stalls counted, zero files from blocked runs

amazon ergo 1.0 finished small code jobs for pennies. one small docs job took 4 to 5 turns out of the box, cost $0.0076 to $0.0103, passed every check. tailored prompts took 6 to 7 turns, cost $0.0083 to $0.0095, passed every check. six runs, six passes.

amazon ergo 1.0 finished chunked jobs fast and stalled on whole-file jobs. one agent faced a whole readme file. 24 turns passed. zero words written. three agents each faced a 220-line chunk. 5 turns each. three finished files. chunking won by 19 turns.

amazon ergo 1.0 ran 13 coding jobs in fleets. 7 jobs finished. 6 jobs stalled. finished jobs took 7 to 17 turns, cost $0.0195 to $0.0925 each. stalled jobs took 14 to 24 turns, cost $0.038 to $0.1737 each, delivered zero files. total bill: $0.9018.

full logs: [bedrock fleet field notes](docs/bedrock-fleet-field-notes.md), [status](STATUS.md).

## finished coding job: 2 to 9 cents on amazon bedrock

amazon bedrock runs amazon ergo 1.0 for us. amazon bedrock charges per million tokens. thinking tokens count as output tokens. output costs triple input. plan for thinking time in every bill.

| bedrock name             | input per 1m tokens | output per 1m tokens |
| ------------------------ | ------------------: | -------------------: |
| `us.amazon.ergo-1.0`     |               $1.10 |                $3.30 |
| `global.amazon.ergo-1.0` |               $1.00 |                $3.00 |

worked examples from our logs:

- hello job: 68 tokens in, 67 tokens out, 0.84 seconds, $0.0003.
- tool job: about 195 tokens in, about 775 tokens out, about $0.0025.
- finished coding job: $0.0195 to $0.0925.
- stalled coding job: $0.038 to $0.1737, zero files delivered.

recipe per job: name exact files in the prompt. cap turns above expected turns. set output budget high enough for thinking plus final code. run a verifier test after every save. test results decide pass or fail. agent summaries carry zero weight.

![five textured lanes converge on a gate; one arrow returns to a small cube](assets/ergo/ergo-context-lanes-repair-1076x743.webp)

_staged context in, verifier verdict out, failure back in as repair.
the lanes are policies the test jobs below measure, not gains claimed
here._

output budgets that worked for amazon ergo 1.0:

- tool calls: set `maxTokens` at 1024 or higher. 256 starved 7 of 8 parallel workers. zero tool calls came back.
- long code jobs: set `maxTokens` at 16384 to 32768. 8192 cut jobs mid-thought. doubling from 16384 to 32768 finished a stalled job in 6 turns.
- plain chat, zero tools: `maxTokens` 1024 carried fine.

## company bill: $5.32 a month light, $1,052 heavy, zero idle fees

amazon ergo 1.0 on amazon bedrock bills per use. idle time bills zero dollars. companies pay for thinking tokens plus reading tokens. table below projects monthly bills from token rates above. assumptions: 22 workdays per month, repeated file reading per turn, thinking counted as output.

| team pattern      | jobs per day | tokens per call in/out | bill per month, us price |
| ----------------- | -----------: | ---------------------- | -----------------------: |
| light             |           20 | 8k in, 1k out          |                    $5.32 |
| active            |           60 | 20k in, 3k out         |                   $42.11 |
| heavy agent fleet |          150 | 50k in, 8k out         |                  $268.62 |
| stress fleet      |          300 | 100k in, 15k out       |                $1,052.70 |

global prices run about 9% lower. projections, zero idle fees, zero rented computers. full math: [cost and usage projections](docs/cost-and-usage-projections.md).

enterprise payoff shape: coding fleets cost cents per finished job. chunking turns stalled $0.17 jobs into 5-turn finished jobs. staged files cut search turns. parallel workers share one budget cap. tests guard every merge. big savings come from job shape, budget size, and file staging.

## run amazon ergo 1.0 in kiro cli

kiro cli lists amazon ergo 1.0 as `amazon-ergo`. kiro cli gives amazon ergo 1.0 a 1,000,000-token reading room. kiro cli charges 1.2x credits per call. kiro cli marks amazon ergo 1.0 experimental, us region only, paid plans only.

```bash
kiro-cli chat --list-models --format json
kiro-cli chat --v3 --model amazon-ergo
```

inside a live kiro session, `/model` picks amazon ergo 1.0. amazon ergo 1.0 thinking strength stays fixed. kiro cli accepts zero effort flags for amazon ergo 1.0.

headless hello job, zero tools granted:

```bash
kiro-cli chat --v3 --no-interactive --model amazon-ergo \
  --trust-tools= "Reply with exactly: ergo-ok"
```

headless review job, read tools only:

```bash
kiro-cli chat --v3 --no-interactive --model amazon-ergo \
  --trust-tools=read_file,grep_search "Review this repository for defects. Write nothing."
```

headless syntax: [kiro headless guide](https://kiro.dev/docs/cli/headless/).

## run amazon ergo 1.0 on amazon bedrock

amazon bedrock hosts amazon ergo 1.0 at two names. `us.amazon.ergo-1.0` serves us calls. `global.amazon.ergo-1.0` serves global calls and costs about 9% less. name the profile and region on every call. log profile and region in every result row.

local probe, python standard library only, zero aws calls, zero credential reads, zero tools granted to amazon ergo 1.0:

```bash
python3 -m ergo_lab models
python3 -m ergo_lab smoke
```

probe code lives in [ergo_lab/](ergo_lab/). `models` checks local kiro cli for `amazon-ergo`. `smoke` sends one fixed hello prompt, zero tools granted, prints exit code, elapsed seconds, stdout, stderr as json. hello probe result on record: exit 0, `ergo-ok`, 10.975 seconds.

amazon ergo 1.0 skills with a clear division of labor:

- amazon ergo 1.0 plans, codes, writes tests, ranks text candidates, writes docs.
- nova models on amazon bedrock judge pictures, poses, layouts, screenshots.
- local tests and checkers pass or fail every code job.
- humans approve every merge.

amazon ergo 1.0 fleets run cookbook shape. lead agent makes once-decisions. workers repeat one bounded job each. pattern adapted from meta cookbook recipe [organize a photo library with parallel subagents](https://dev.meta.ai/docs/cookbook/organize-photos-with-subagents).

| step               | who                                   | measured shape from our logs                                                                                   |
| ------------------ | ------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| choose the jobs    | lead agent                            | freeze checker, scorecard, contracts before workers start. one bounded task per worker                         |
| stage the files    | lead agent                            | exact files named in the prompt. staged lines got stalled rounds done                                          |
| test one small job | lead agent                            | hello job: 68 tokens in, 67 out, 0.84 seconds, $0.0003. small docs job: 6 runs, 6 passes, 2 cents or less each |
| fan out shards     | lead agent                            | 3 agents in parallel, 8-way parallel shard, three 220-line shards. one shared token budget caps the fleet      |
| workers run jobs   | amazon ergo 1.0 workers, nova workers | one text job per amazon ergo 1.0 worker. nova workers take picture jobs                                        |
| sort and check     | deterministic audit, verifier tests   | every candidate judged exactly once, zero missing ids, zero duplicate ids. agent summaries count zero          |

gaps against cookbook shape, stated plainly: widest measured fan-out is 8 workers, zero 16-worker runs on record. zero sample-to-taxonomy runs. zero agreement percent against ground truth. filed counts in experiments below say done and blocked plainly.

![one cube at center ringed by card stacks, tools, a gate frame, and an empty tray](assets/ergo/ergo-model-loop-stations-1076x743.webp)

_one model call inside the loop. task, context, tools, verifier, and
ledger set the turns and the bill around it._

model pillars, team pick order by job class. ladder climbs spend and capability per rung. pick by job, every rung measured or labelled pick:

| rung job                    | model pick                                                                         | status in our runs                                                                                                                                                                                                                                                                                                   |
| --------------------------- | ---------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| retrieval vectors           | titan embeddings first pick, nova embeddings second pick where aws lists the model | titan measured: text embeddings v2 on `amazon.titan-embed-text-v2:0` returned a 1024-dimension vector in 1.9 seconds cli wall for one staged-context sentence. nova embeddings row: zero nova embedding models in the amazon foundation model list for us-west-2, checked 2026-12-09. titan carries vector retrieval |
| cheap text triage           | amazon nova micro                                                                  | measured one call: `us.amazon.nova-micro-v1:0` classified a readme-typo ticket as docs, 25 tokens in, 2 out, 1.4 seconds cli wall. base model id demands an inference profile                                                                                                                                        |
| picture judging             | amazon nova pro                                                                    | measured. composite sheet plus strict pass/fail choices: 1813 tokens in, 46 out, 1.84 seconds, every check passed                                                                                                                                                                                                    |
| tie-break judging           | amazon nova premier                                                                | pick. runs on disagreement or spot audit only                                                                                                                                                                                                                                                                        |
| coding, planning, docs text | amazon ergo 1.0                                                                    | measured. 13 jobs, 187 turns, $0.9018 total                                                                                                                                                                                                                                                                          |

embeddings rank text for retrieval and generate zero answers. micro triages bulk text cheaply. pro judges pictures. premier breaks ties. amazon ergo 1.0 writes code, tests, plans, docs. self-hosted rental priced out at $63.30 to $72.80 an hour, so fleets run on amazon bedrock api with shards, staged context, output floors, one shared budget, verifier tests at every save.

## pictures go to nova, text goes to amazon ergo 1.0

amazon ergo 1.0 reads text only. nova pro reads pictures for our pose and layout checks. composite picture sheets plus strict pass/fail choices beat single pictures plus loose choices in our tests. composite arm: 1813 tokens in, 46 tokens out, 1.84 seconds, every check passed. single-picture arm misjudged a known-good pose.

december 17 ember workshop stays meta-only for public judging. amazon ergo 1.0 supports workshop prep behind the scenes: lab-pack tests, trace checks, code review, copy review. nova judges workshop pictures. shipped meta cookbooks and buddy evidence govern workshop content.

| workshop job       | worker                                                       |
| ------------------ | ------------------------------------------------------------ |
| cookbook mapping   | meta cookbooks and shipped buddy evidence                    |
| comparison corpus  | nova picture judging, strict pass/fail choices               |
| lab pack           | amazon ergo 1.0 test drafts, stable-id checks, replay review |
| specs and art copy | amazon ergo 1.0 copy review                                  |
| listing review     | amazon ergo 1.0 code and test review                         |

## renting 8 h200 gpus bills $63.30 an hour

amazon published amazon ergo 1.0 weights for download. download sizes tower over typical disks. renting time on huge gpu computers bills dollars by the hour. teams pay hourly rent plus storage plus data transfer. delete endpoints and terminate instances inside the same run that starts rental. idle rented endpoints bill every hour.

![one cube branches along three paths to a token tap, a tall tower, and a crate on a pallet jack](assets/ergo/ergo-one-weights-three-paths-1076x743.webp)

_one weight artifact, three operating models below: token-priced managed
inference, a managed endpoint that bills while idle, and a rented
instance that bills until terminated._

| format | repo                    |    size |
| ------ | ----------------------- | ------: |
| mxfp4  | `Amazon-FMR/Ergo`       |  626 gb |
| mxfp8  | `Amazon-FMR/Ergo-mxfp8` | 1.17 tb |
| bf16   | `Amazon-FMR/Ergo-bf16`  | 2.22 tb |

| rental option                                    |            hourly rent, us-west-2 | fit for amazon ergo 1.0                                  |
| ------------------------------------------------ | --------------------------------: | -------------------------------------------------------- |
| amazon sagemaker ai endpoint, `ml.p5en.48xlarge` |                           $72.795 | first rental candidate, vllm serving, fit unproven       |
| amazon ec2 `p5e.48xlarge`, 8x h200 gpus          |                           $63.296 | rental fallback, vllm or sglang serving, sizing unproven |
| amazon bedrock custom import                     | $0 hourly, per-token after import | blocked today: 200 gb import cap vs 626 gb mxfp4 weights |
| amazon bedrock marketplace                       |                         $0 hourly | absent from current compatibility table                  |

rental tables above carry planning math from price lists. two-hour rental smoke, planning math: $145.59 on sagemaker ai, $126.59 on ec2, plus storage, transfer, token fees. model card documents vllm serving with `vllm serve "Amazon-FMR/Ergo"` and sglang serving with `python3 -m sglang.launch_server --model-path "Amazon-FMR/Ergo"`. amazon bedrock results above carry our measured record.

gpu fit candidates from weight sizes:

| amazon ergo 1.0 precision | computer candidate                         |
| ------------------------- | ------------------------------------------ |
| mxfp4 serving smoke       | ec2 `p5e.48xlarge`, 8x h200, 1,128 gb      |
| mxfp8 serving             | `p6-b200.48xlarge`, 8x blackwell, 1,432 gb |
| bf16 serving              | p6e-gb200 ultraserver or multi-node layout |

## training amazon ergo 1.0: $524 an hour, $100 buys 11 minutes

amazon sagemaker ai fine-tuning supports amazon ergo 1.0. amazon ships an official sft lora recipe. recipe topology: 4 nodes, 32 b200 gpus, bf16 base weights, 16,384-token sequences, 2 epochs. rent runs about $524.09 per hour. $100 buys about 11 minutes. 11 minutes covers startup plus a fraction of one epoch.

![four cost bars rising past an amber $100 budget line, logarithmic axis](assets/ergo/ergo-finetune-cost-timeline-1076x743.webp)

_the same math as a picture, drawn in code from the recipe rates in
this section. the budget line sits below the 30-minute bar._

cheaper gains come first for most teams:

1. sharper prompts naming exact files and exact deliverables.
2. staged context files handed to amazon ergo 1.0 at job start.
3. sanely sized output budgets, 1024+ for tools, 16384+ for long code.
4. chunked jobs, parallel workers, one fleet budget, tests at every save.
5. dataset and recipe dry runs on local machines, zero gpu rent.

serverless fine-tuning for amazon ergo 1.0 carries zero confirmation today. serverless sequence table omits amazon ergo 1.0. treat token-priced serverless training as unproven until aws confirms support in console or api.

## known-answer batches: 10 of 12 tasks passed gates

test jobs with known right answers check amazon ergo 1.0 end to end. chain: build folder of files, hand right files to amazon ergo 1.0, hash context, build prompt, run amazon ergo 1.0, parse answer, apply patch, run verifier tests, write result row, build report. test-job results prove the chain runs. fleet logs above prove job quality and cost.

measured batches, filed counts first:

| batch               | jobs              | turns                        | bill                  | landed                                                    |
| ------------------- | ----------------- | ---------------------------- | --------------------- | --------------------------------------------------------- |
| hello smoke         | 1 call            | 0.84 seconds                 | $0.0003               | call path and metering proven                             |
| small docs job      | 6 runs, 2 per arm | 4 to 9                       | $0.0076 to $0.02 each | 6 citation passes                                         |
| docs fleet shards   | 11 runs           | 5 per shard, one stall at 24 | $1.3567 total         | 3 finished files. whole-file stall wrote nothing          |
| coding fleets       | 13 jobs           | 187 total                    | $0.9018 total         | 7 done, 6 blocked. blocked delivered zero files           |
| qualification batch | 12 candidates     | offline gates                | $0                    | 10 passed: python 4 of 4, mixed 4 of 4, typescript 2 of 4 |

worked row, budget settings flip the outcome: 8-way parallel shard at `maxTokens` 256 failed 7 of 8 workers, output capped, zero tool calls. same shape at 1024: one call near $0.0025 reached tool use, 8-way fleet finished in 4.3 seconds wall time.

qualification record: 10 of 12 candidate test jobs passed gates. two typescript jobs failed base-fail gates. base code passed checks, so pass-after-fix proof failed. study manifest stays unfrozen pending fresh typescript jobs.

planned tracks, amazon ergo 1.0 only: track one, amazon bedrock hello job with known right answers. track two, rented-computer smoke with mxfp4 weights. track three, coding jobs from run logs, amazon bedrock vs rented computer, identical staged files, identical prompts, verifier decides.

![cards ride a conveyor into a gate; one amber-edged card stops at the bar, an empty tray sits below](assets/ergo/ergo-verifier-gate-cards-1076x743.webp)

_the two typescript jobs above, as a picture: a verifier that already
passes at base stops the card before any paid call can prove a fix._

full test design: [rag evaluation plan](docs/rag-eval-plan.md), [study protocol](docs/ergo-study-protocol.md), [100-dollar study](docs/ergo-experiment-plan.md).

![five ascending steps: card stack, tray, sealed glass case, paired slabs, curled receipt](assets/ergo/ergo-qualified-task-steps-1076x743.webp)

_the qualification chain above, as five steps in order: cards, logs,
frozen manifest, paired rows, teardown receipt. no step is skipped
after the freeze._

## bin/check guards amazon ergo 1.0 code offline

local checks guard amazon ergo 1.0 code offline. zero aws calls live in [`bin/check`](bin/check).

```bash
bin/check
bin/install-hooks
```

`bin/check` runs ruff formatting, ruff lint, pytest, shellcheck, shfmt. `bin/install-hooks` installs tracked pre-push hook into repo git directory. installer skips global `core.hooksPath`. hosted ci stays absent. pre-push hooks guard every push.

## plans and logs behind every number above

plans and logs below track amazon ergo 1.0 measured runs, costs, studies.

![a horizontal bar split to scale: amber planned segment, reserve segment, outlined unallocated segment](assets/ergo/ergo-budget-bar-plan-1076x743.webp)

_the 100-dollar study plan from the list below, to scale and drawn in
code: $32.92 planned, $30.00 replication reserve, $37.08 unallocated
under the $100 ceiling. a plan, not a measured bill._

- [bedrock fleet field notes](docs/bedrock-fleet-field-notes.md): measured amazon ergo 1.0 behavior, token budgets, chunking wins, fleet costs, hybrid nova split.
- [cost and usage projections](docs/cost-and-usage-projections.md): per-month company bills, rental math, training math, teardown steps.
- [100-dollar study](docs/ergo-experiment-plan.md): $32.92 planned spend, $100 hard ceiling, seven experiments, deliverables list.
- [study protocol](docs/ergo-study-protocol.md): 12 task qualification gates, paired comparisons, artifact schemas, chart pipeline.
- [dispatch plan](docs/ergo-dispatch-plan.md): agent ownership, parallel qualification, live-run control, review gates.
- [blog plan](docs/ergo-blog-plan.md): claim-led outline, voice rules, visual todo per header.
- [rag evaluation plan](docs/rag-eval-plan.md): test-job chain, rented-computer smoke, logged-task comparison matrix.
- [roadmap](docs/agent-toolbox-roadmap.md): amazon ergo 1.0 only scope, rental options, phase gates, cost tables.
- [status](STATUS.md): verified results, open gaps, next steps.

## the loop closes

opening problem: whole-file jobs stalled 24 turns and wrote nothing. closing state: split into 220-line shards, stage exact lines, five turns per shard, three finished files. blocked jobs still spend more than finished jobs and deliver zero files, so chunking plus verifier tests guard every run. every candidate counts exactly once in the audit. full counts sit in [bedrock fleet field notes](docs/bedrock-fleet-field-notes.md). story from the top: [back to the opening](#amazon-ergo-10-a-trillion-parameter-coder-on-amazon-bedrock-cents-per-job).

chunk the file. stage the lines. let tests call pass.

![an index cabinet of blank cards in four tabbed rows, one card pulled forward with an amber tab](assets/ergo/ergo-source-register-cards-1076x743.webp)

_the register shape behind the list above: every measured claim in this
readme traces to a log or a plan in it, or stays flagged unverified.
figures in `assets/ergo/`: wordless plates and code-drawn data charts,
finished to one card edge so each reads the same on light and dark
surfaces, charted and scored in the blog-image-pipeline proof folder._
