# Getting to Know the Amazon Ergo Open-Weight Coding Model

amazon ergo 1.0 is a text-only coding model that amazon released on december 1, 2026. the trained model files (the weights) are public, so ergo can run in three places: amazon bedrock, aws gpu machines, or local hardware. this page covers what ergo is, what makes agent jobs finish, and what each way of running it costs. measured numbers are bedrock runs from the committed logs in `runs/`; estimates and untested plans are labeled.

> **image request:** hero. ergo as a text-only engine at a workbench: code, logs, and test output flowing in and out, a picture held up and turned away. no numbers in the image.

## Meet ergo

_what the model is, how big, and what it is good at._

### a text model for software work

ergo reads and writes text, code, and tool calls. typical jobs: plan a change, edit code, write tests, review a diff, read long logs, traces, and json. ergo cannot read images; bedrock rejects any request that includes one.

ergo reasons before every answer. that hidden reasoning counts as output tokens and is billed as output, so a two-line answer can carry thousands of billed tokens. the reasoning cannot be turned off or turned down.

### size, experts, and memory

ergo has 1.1 trillion parameters. parameters are the learned numbers inside a model; more of them usually means more capability, and more memory to hold them.

ergo is a mixture-of-experts model. its layers hold 256 expert blocks, and a router sends each token (a word piece, about three quarters of a word) to 8 of them, plus 1 shared expert that always runs. only about 55 billion parameters do work for any one token, so each token costs far less compute than the full size suggests. all 1.1 trillion parameters still have to sit in gpu memory, which is what makes self-hosting expensive.

one request can hold 1,048,576 tokens of input, enough for a large repository. one reply can run to 128k tokens, reasoning included.

the aws model card gives a knowledge cutoff of may 2026, and the hugging face card says june 2026. ergo ships under the amazon ergo open-weights license, which allows commercial use under amazon's acceptable use policy. sources: [hugging face model card](https://huggingface.co/Amazon-FMR/Ergo), [aws bedrock model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html), [aws product page](https://aws.amazon.com/products/ergo/).

![mixture of experts: one token through a router, 8 of 256 blocks lit plus 1 always-on](assets/charts/ergo-moe-1076x743.png)
_one token in · 8 of 256 lit · 1 shared always on · 247 dark in memory_

### companion amazon models

ergo does the text work. pictures and search vectors go to other amazon models on bedrock.

| model                      | model id                                   | what the model does                                                                 | typical role next to ergo                                                                                                                                                                                                                                                                               |
| -------------------------- | ------------------------------------------ | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| nova pro                   | `us.amazon.nova-pro-v1:0`                  | reads text, images, and video; writes text                                          | judges images. for rendered poses, a composite view with a strict pass or fail answer passed where a single view with a loose answer misjudged a known good pose                                                                                                                                        |
| nova lite, nova 2 lite     | see model cards                            | same inputs as nova pro, cheaper and less capable                                   | pre-screens large image batches before a stronger judge; never gives the final pass                                                                                                                                                                                                                     |
| nova micro                 | `us.amazon.nova-micro-v1:0`                | text in, text out; the fastest and cheapest nova                                    | sorts and labels short text. on 2026-12-09 one call labeled a readme-typo ticket as docs: 25 tokens in, 2 out, 1.4 seconds. an on-demand call to the plain model id `amazon.nova-micro-v1:0` is rejected because it names no inference profile; the same call through `us.amazon.nova-micro-v1:0` works |
| titan text embeddings v2   | `amazon.titan-embed-text-v2:0`             | turns text into a vector, a list of numbers where similar text gets similar numbers | picks which files go into a prompt. on 2026-12-09 one sentence returned a 1024-number vector in 1.9 seconds                                                                                                                                                                                             |
| nova multimodal embeddings | `amazon.nova-2-multimodal-embeddings-v1:0` | turns text, images, audio, or video into vectors                                    | search across mixed media. the [model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-amazon-nova-multimodal-embeddings.html) lists us-east-1 and us-gov-west-1, not us-west-2                                                                                             |

none of these models draws or edits pictures. the [amazon model reference](#reference-amazon-models-on-bedrock) at the end lists every amazon model on bedrock.

### good fits and poor fits

good fits:

- feature work, refactors, and code migrations backed by tests.
- debugging, test generation, and review where the agent runs the check itself.
- reading and changing a whole repository in one context window.
- trace, log, and json analysis.

poor fits:

- photos, screenshots, or diagrams.
- merges without review. amazon says ergo's first-try accuracy trails the strongest closed models and recommends verifying its output.
- simple, high-volume calls, where the fixed reasoning adds cost and no value.
- general-knowledge or scientific questions that need the strongest available model.

## Using ergo as a coding agent

_the agent loop, the settings that decide whether a job finishes, and worked examples with measured cost._

### the agent loop

an agent harness turns ergo into a coding agent. the harness in this repo, `ergo_lab/agent.py`, makes a separate git worktree (a second checkout of the target repo) for each job, then loops:

1. it sends ergo the task, the conversation so far, and a list of tools through the bedrock converse api (`aws bedrock-runtime converse`).
2. ergo replies with a tool call: a tool name and its arguments, such as `read_file` with a path, or `run_tests`.
3. the harness runs that tool in the worktree and sends the output back as the next message.

one round of this loop is a turn. a job ends when ergo calls `finish`, or blocks when it hits its turn limit. the harness records whether the tests, checks, and gate passed; ergo's own summary of its work does not count as a pass.

![agent loop: harness and ergo passing task plus tools, a tool call, and the tool output, with a turn counter beside](assets/charts/ergo-agent-loop-1076x743.png)
_task + tools · tool call · tool output · finish or cap_

### settings that decide whether a job finishes

**call ergo through an inference profile.** bedrock lists ergo under the model id `amazon.ergo-1.0`, but on-demand calls go through one of two cross-region inference profiles: `us.amazon.ergo-1.0` (us regions only) or `global.amazon.ergo-1.0` (any supported region). these are the only two prices on the aws model card. leave out temperature, which bedrock rejects for ergo, and any reasoning-effort setting, which ergo does not have.

**leave enough output room.** `maxTokens` is the request setting that caps the tokens in one reply, and the cap includes the hidden reasoning. a low cap lets ergo spend the whole budget reasoning, so the tool call or code never arrives. measured results:

| job type            | `maxTokens`      | result                                        |
| ------------------- | ---------------- | --------------------------------------------- |
| tool call           | 256              | 7 of 8 parallel workers returned no tool call |
| tool call           | 1024             | works; the floor for any tool call            |
| long code or report | 8,192 and 16,384 | cut off mid-task                              |
| long code or report | 32,768           | a retry finished in 6 turns                   |

**split big files.** an agent asked to audit a whole readme used 24 turns and wrote nothing. the same audit split into three 220-line pieces finished in 5 turns per piece.

**name the files.** a prompt that lists the exact files to read keeps the agent from spending turns on search. on a tiny one-file edit, naming files made no difference.

**let tests decide.** count a job as done only when the target repo's own tests or checks pass.

> **image request:** `maxTokens` as a cup. reasoning fills it from the bottom; at 256 the cup overflows before any tool call; at 1024 a tool call sits on top.

### worked example: animating a sign

blender-asl-cheremes is a project that animates american sign language signs on 3d characters for a website (public mirror: `BryanChasko/blender-asl-cheremes-public`). each sign needs keyframe timing, a hand path that clears the body, and an exported animation clip. reference timing comes from asllvd, a research dataset of recorded signs.

for these jobs the harness gives ergo 17 tools: file tools (`list_files`, `read_file`, `search_text`, `write_file`, `edit_file`), project tools (`set_layout`, `run_fit`, `apply_fit`, `run_tests`, `run_checks`, `run_gate`, `export_clip`, `verify_clip`, and three more), and `finish`.

a finished `goodbye` job, from `runs/ergo-agent-20261204-r5/goodbye/`:

| turn   | ergo called                                                       | the harness returned                                                     |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------------ |
| 1      | `read_file .ergo/summary.json`                                    | asllvd timing for goodbye: a 16.4-frame movement at 24 frames per second |
| 2      | `set_layout` start 8, start hold 12, end 28, end hold 32, rest 44 | the layout, saved                                                        |
| 3 to 4 | `run_fit` on one character, then `apply_fit`                      | a hand path that clears the body, written as keyframes                   |
| 5      | `run_tests` and `run_gate`                                        | `171 passed`; the pose gate passed on all four characters                |
| 6      | `run_checks`                                                      | the repo checks passed                                                   |
| 7 to 8 | `export_clip`, `verify_clip`                                      | `sign-goodbye.glb` exported and verified                                 |
| 9      | `finish`                                                          | job done                                                                 |

9 turns, 10 tool calls, $0.022 in model fees.

![goodbye job as a strip of 9 frames, one per turn, each with the tool name and a one-word result](assets/charts/ergo-goodbye-strip-1076x743.png)
_9 turns · 10 tool calls · $0.022 on bedrock_

### other logged job types

- **docs.** audit and rewrite a repo readme, then write an agent guide for it, with writes limited to named files. 11 runs cost $1.3567.
- **pipeline.** parallel agents write scoring heuristics, a context builder, and a joint-range checking script, then generate candidate hand poses for one sign.
- **one small edit, with and without extra context.** six runs, 2 per setup, all passed the citation check. without extra context: 4 to 5 turns, $0.0076 to $0.0103 each. with extra context: 9 turns at about $0.02 each, then 6 to 7 turns at $0.0083 to $0.0095 after a prompt fix. extra context gave no gain at this size.

### cost and finish rate

all logged runs used amazon bedrock in us-west-2 through `us.amazon.ergo-1.0`. 13 agent jobs, from the 8 agent runs that wrote task reports, cost $0.9018 in model fees over 187 turns ([field notes](docs/bedrock-fleet-field-notes.md)). 7 finished, at $0.0195 to $0.0925 each. 6 ended blocked: each hit its turn limit and wrote nothing, at $0.038 to $0.1737 each. blocked jobs tended to cost more than finished ones. every logged bedrock call, across 33 run folders, totals $5.377 ([run logs](docs/run-logs.md)).

![chart of the 13 jobs: one bar per job in turns, finished and blocked in two colors, cost at each bar end](assets/charts/ergo-jobs-1076x743.png)
_7 finished · 6 blocked · $0.9018 over 187 turns_

## Running ergo: five setups and their bills

_per-token, per-credit, and per-hour options, from a few cents to a gpu cluster._

| setup                                | where ergo runs         | how billing works                             | numbers in this guide                   |
| ------------------------------------ | ----------------------- | --------------------------------------------- | --------------------------------------- |
| aws serverless: amazon bedrock       | amazon's hosted copy    | per token; nothing when idle                  | measured runs and published prices      |
| subscription: kiro cli               | kiro's service          | kiro credits from a monthly plan              | published credit prices                 |
| aws self-hosted: ec2 or sagemaker ai | rented aws gpu machines | per hour while the machine runs, idle or busy | published hourly prices and memory math |
| local self-hosted                    | gpus on owned hardware  | hardware and power                            | memory math                             |
| trainable: sagemaker ai lora         | rented aws gpu cluster  | per hour of training                          | published recipe and hourly price       |

per-token and per-hour prices do not compare directly. a per-hour machine costs the same whether ergo handles one request or a thousand.

![the five setups as five doors in a row: per token, per credit, per hour, owned hardware, per training hour](assets/charts/ergo-five-doors-1076x743.png)
_five doors · five bills · same weights_

### aws serverless: amazon bedrock

| profile                  | where requests run             | input, per 1m tokens | output, per 1m tokens |
| ------------------------ | ------------------------------ | -------------------- | --------------------- |
| `global.amazon.ergo-1.0` | any supported region worldwide | $1.00                | $3.00                 |
| `us.amazon.ergo-1.0`     | us regions only                | $1.10                | $3.30                 |

bedrock has no gpu sizing and no hourly charge. measured costs:

- one hello message: 68 tokens in, 67 out, 841 ms, about $0.0003.
- one tool call at `maxTokens` 1024: about $0.0025.
- finished agent jobs: 2 to 9 cents each.

bedrock knowledge bases, the managed retrieval feature, does not support ergo, so retrieval has to live in the application.

**estimates, not measurements.** [cost and usage projections](docs/cost-and-usage-projections.md) prices one developer's month at 22 workdays. the unit is model calls, not typed prompts; one coding task can make 10 to 50 calls. 20 small calls a day comes to about $5.32 a month on `us.amazon.ergo-1.0`. a stress test of 300 large calls a day comes to about $1,052.70.

### subscription: kiro cli

kiro is an ai coding assistant, and the kiro cli offers ergo as `amazon-ergo`. kiro bills in credits, not tokens. the kiro model table gives ergo a credit multiplier, not a per-token price.

- **availability.** the [kiro model table](https://kiro.dev/docs/models/) lists ergo as experimental and on paid plans only. individual subscribers use the us profile. on the eu profile, ergo is a preview for kiro enterprise organizations and uses global cross-region inference.
- **multiplier.** ergo costs 1.2x the credits of kiro's auto model. a task that uses 10 credits on auto uses 12 on ergo.
- **plan credits.** pro is $20 a month for 1,000 credits, pro+ $40 for 2,000, pro max $100 for 5,000, and power $200 for 10,000. every plan works out to $0.02 per included credit ([billing](https://kiro.dev/docs/billing/)). plan credits reset each month.
- **add-on credits.** once plan credits run out, paid plans can buy add-on credits at $0.04 each, twice the plan rate, in packs from $5 (125 credits) to $100. add-on credits last 12 months, and kiro spends plan credits first ([add-on credits](https://kiro.dev/docs/billing/add-on-credits/)). with both used up, kiro pauses until the next purchase or the monthly reset.
- **worked example.** the 12-credit ergo task above costs $0.24 from plan credits or $0.48 from add-on credits.

```bash
kiro-cli chat --list-models --format json
kiro-cli chat --v3 --model amazon-ergo
```

inside a session, `/model` switches models. skip `--effort`; ergo's reasoning is fixed. a headless run with no tools:

```bash
kiro-cli chat --v3 --no-interactive --model amazon-ergo \
  --trust-tools= "Reply with exactly: ergo-ok"
```

a read-only review that trusts only the read tools:

```bash
kiro-cli chat --v3 --no-interactive --model amazon-ergo \
  --trust-tools=read_file,grep_search "Review this repository for defects. Do not edit."
```

headless syntax: [kiro headless documentation](https://kiro.dev/docs/cli/headless/).

### aws self-hosted: ec2 or sagemaker ai

the weights download in three precisions. precision is the number of bits that store each parameter. fewer bits mean smaller files and less gpu memory, at some cost to accuracy.

| precision | bits per parameter                     | repository              | download size |
| --------- | -------------------------------------- | ----------------------- | ------------- |
| mxfp4     | 4, in blocks that share a scale factor | `Amazon-FMR/Ergo`       | 626 gb        |
| mxfp8     | 8, in blocks that share a scale factor | `Amazon-FMR/Ergo-mxfp8` | 1.17 tb       |
| bf16      | 16                                     | `Amazon-FMR/Ergo-bf16`  | 2.22 tb       |

the full weights must fit in gpu memory, with room left for the kv cache (the model's working memory for the current context), activations, and the serving program. headroom below is gpu memory minus weight size:

| precision       | 8x h200 node, 1,128 gb (ec2 `p5e.48xlarge`) | 8x b200 node, 1,432 gb (ec2 `p6-b200.48xlarge`) |
| --------------- | ------------------------------------------- | ----------------------------------------------- |
| mxfp4, 626 gb   | fits, 502 gb headroom                       | fits, 806 gb headroom                           |
| mxfp8, 1,170 gb | does not fit, 42 gb short                   | fits, 262 gb headroom                           |
| bf16, 2,220 gb  | does not fit, 1,092 gb short                | does not fit, 788 gb short                      |

bf16 needs a p6e-gb200 ultraserver or a multi-node layout. these fits are memory math, not tested serving setups; the model card names no minimum gpu setup. the card documents two serving programs, `vllm serve "Amazon-FMR/Ergo"` and `python3 -m sglang.launch_server --model-path "Amazon-FMR/Ergo"`.

![three weight blocks set into two gpu trays, showing which fit and the headroom left in each](assets/charts/ergo-weight-trays-1076x743.png)
_626 / 1170 / 2220 gb · trays 1128 / 1432 gb · math, not serving_

on-demand prices in us-west-2, for the mxfp4 node:

| machine                                            | per hour | 2-hour smoke test | minutes per $100 |
| -------------------------------------------------- | -------- | ----------------- | ---------------- |
| ec2 `p5e.48xlarge`                                 | $63.296  | $126.59           | about 94.8       |
| sagemaker ai `ml.p5en.48xlarge` (managed endpoint) | $72.795  | $145.59           | about 82.4       |

![hourly rent bars: sagemaker $72.80 and ec2 $63.30 per hour, two-hour smokes $145.59 and $126.59](assets/charts/rental-hourly.png)

these prices exclude storage, data transfer, and the bedrock token fees for comparison runs. an always-on sagemaker ai endpoint bills every hour it exists, idle or busy, so each test run deletes the endpoint and its configuration, or terminates the ec2 instance, before it ends. for occasional repeated runs, asynchronous inference can scale to zero and is the first thing to check. sagemaker serverless inference cannot run ergo: 6 gb memory limit, no gpus.

a first smoke test: run the same tasks on sagemaker ai, then on ec2 if quota, container support, or memory fit blocks sagemaker, and record startup time, serving speed, and cost next to the bedrock numbers ([roadmap](docs/agent-toolbox-roadmap.md#cost-projections-and-teardown)).

### blocked: bedrock custom model import

custom model import uploads model weights to bedrock, which then serves them without a machine to manage. it does not bill per token. it bills per custom model unit (cmu), a slice of serving capacity whose count bedrock sets at import time from the model's architecture, size, and context length.

| charge    | us-west-2 price             | billing                                                                                                         |
| --------- | --------------------------- | --------------------------------------------------------------------------------------------------------------- |
| inference | $0.05718 per cmu per minute | 5-minute windows from the first call; scales to zero after 5 idle minutes, with a cold start of tens of seconds |
| storage   | $1.95 per cmu per month     | while the imported model exists                                                                                 |
| import    | $0                          |                                                                                                                 |

prices are from the aws price list api (service `AmazonBedrock`, region us-west-2, checked 2026-12-10) and the [bedrock pricing page](https://aws.amazon.com/bedrock/pricing/). for scale, aws says a llama 3.1 70b model with 128k context needs 8 cmus, which is $0.457 a minute, about $27.45 an hour while active.

ergo fails three [import limits](https://docs.aws.amazon.com/bedrock/latest/userguide/model-customization-import-model.html):

- **size.** text model weights must be under 200 gb. the smallest ergo weights are 626 gb.
- **architecture.** the supported list is mistral, mixtral, flan, llama, gptbigcode, qwen, and gpt-oss. ergo's config names its own architecture, `ErgoForCausalLM`.
- **context.** the maximum context must be under 128k tokens. ergo's is 1,048,576.

### local self-hosted

the same files run on owned hardware with enough gpu memory. the 8x h200 node above holds 1,128 gb, or 141 gb per card. the smallest weights, 626 gb, need more than four such cards before any headroom, so a single workstation or personal machine cannot hold ergo.

### trainable: sagemaker ai lora

aws confirms ergo can be fine-tuned on sagemaker ai and publishes a lora recipe. lora trains a small add-on layer instead of changing all 1.1 trillion parameters. the recipe uses 4 `ml.p6-b200.48xlarge` nodes (32 b200 gpus), bf16 base weights, 16,384-token training examples, and 2 passes over the data. the cluster costs about $524.09 an hour, so $100 covers about 11.4 minutes, far short of a useful run. serverless customization does not list ergo. better prompts and retrieval come first, then a local check of the recipe and dataset.

## Plans and limits

_what runs next, and what ergo cannot do today._

### next

1. a paid bedrock study: 12 tasks in python, typescript, and rust, each with and without tailored context. 2 typescript tasks still fail the qualification gate ([study plan](docs/ergo-experiment-plan.md), [protocol](docs/ergo-study-protocol.md)).
2. a first aws self-hosted smoke test on the mxfp4 weights.
3. the same tasks on bedrock and on the self-hosted copy, with identical context, to compare cost and quality directly.
4. more piece-size and `maxTokens` measurements. the split-file result rests on one comparison.
5. raw bedrock calls against a hosted agent runtime, to see whether the runtime changes token cost.

### current limits

- **no images.** ergo reads text only, so pictures go to nova pro.
- **fixed reasoning.** simple calls pay for full reasoning.
- **no temperature on bedrock.** bedrock rejects the setting.
- **no bedrock import.** ergo exceeds the import size, architecture, and context limits.
- **no bedrock knowledge bases.** they do not support ergo.
- **no small-budget fine-tune.** the official recipe runs about $524 an hour.

## For contributors: logs, checks, and docs

_how runs are recorded, checked, and compared._

### run logs

every run writes text logs under `runs/`, committed with the code. writers redact local paths and account ids, `bin/check` blocks secrets, and `python3 -m ergo_lab.runlog ledger runs` rolls every call and task into `runs/ledger/`. [run logs](docs/run-logs.md) covers the fields, the rules, and the loop for comparing one change at a time.

### checks

```bash
bin/check
bin/install-hooks
```

`bin/check` runs ruff formatting, ruff lint, pytest, the run log check, shellcheck, and shfmt. `bin/install-hooks` installs the tracked pre-push hook into this repository's git directory only and leaves any global hooks path alone. there is no hosted ci.

a standard-library probe checks that kiro lists ergo and sends one fixed prompt with no tools. the probe makes no aws call and reads no credentials.

```bash
python3 -m ergo_lab models
python3 -m ergo_lab smoke
```

`smoke` prints the exit code, elapsed time, stdout, and stderr as json. it returns 1 when the model command fails and 2 when the probe fails.

### evaluation tracks

`evals/tasks.json` defines three tracks: a small fixture test on bedrock, the aws self-hosted smoke test on mxfp4 weights, and a task comparison of the two. the fixture test checks the pipeline end to end: retrieval, prompt building, patch application, verification, and result rows.

### ember workshop

the december 17 ember workshop stays meta-only. ergo can help behind the scenes with lab-pack tests, trace checks, and code review. ergo does not judge the comparison images, generate art, or become an attendee prerequisite.

### docs

- [bedrock fleet field notes](docs/bedrock-fleet-field-notes.md): every measured bedrock number.
- [run logs](docs/run-logs.md): what each run records, the ledger, and the improvement loop.
- [cost and usage projections](docs/cost-and-usage-projections.md): monthly bedrock estimates, hosting and training scenarios, teardown.
- [agent toolbox roadmap](docs/agent-toolbox-roadmap.md): serving paths, retrieval, phases and gates.
- [rag evaluation plan](docs/rag-eval-plan.md): fixture test, self-hosted smoke, and comparison design.
- [100-dollar study](docs/ergo-experiment-plan.md) and [study protocol](docs/ergo-study-protocol.md): the planned bedrock study.
- [dispatch plan](docs/ergo-dispatch-plan.md) and [blog plan](docs/ergo-blog-plan.md): roles and the write-up outline.
- [STATUS.md](STATUS.md): dated results and open gaps.

## Reference: amazon models on bedrock

_every first-party model, checked 2026-12-05 against the aws [models at a glance](https://docs.aws.amazon.com/bedrock/latest/userguide/model-cards.html) index, each model card, and the [model lifecycle (legacy)](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle-legacy.html) page._

### active

| model                          | model id                                                     | does                                                             | launched   |
| ------------------------------ | ------------------------------------------------------------ | ---------------------------------------------------------------- | ---------- |
| ergo 1.0                       | profiles `us.amazon.ergo-1.0`, `global.amazon.ergo-1.0`      | text to text, agentic coding                                     | 2026-12-01 |
| nova pro                       | `amazon.nova-pro-v1:0`; us profile `us.amazon.nova-pro-v1:0` | text, image, video to text; 300k context                         | 2024-12-05 |
| nova lite                      | see model card                                               | text, image, video to text; 300k context                         | 2024-12-05 |
| nova micro                     | `amazon.nova-micro-v1:0`                                     | text to text; 128k context                                       | 2024-12-05 |
| nova 2 lite                    | see model card                                               | text, image, video to text; 1m context; optional reasoning       | 2025-12-02 |
| nova multimodal embeddings     | `amazon.nova-2-multimodal-embeddings-v1:0`                   | text, image, audio, video to vector; us-east-1 and us-gov-west-1 | 2025-10-28 |
| nova 2 sonic                   | see model card                                               | speech to speech                                                 | 2025-12-02 |
| nova 2.5 sonic                 | see model card                                               | speech to speech, with tool calling                              | 2026-10-05 |
| titan text embeddings v2       | `amazon.titan-embed-text-v2:0`                               | text to vector; 8k context                                       | 2024-04-30 |
| titan embeddings g1 - text     | `amazon.titan-embed-text-v1`                                 | text to vector; 8k context                                       | 2023-09-28 |
| titan embeddings g1 - text v2  | `amazon.titan-embed-g1-text-02`                              | text to vector; 8k context                                       |            |
| titan multimodal embeddings g1 | `amazon.titan-embed-image-v1`                                | text and image to vector                                         | 2023-11-29 |

### retired

retired models are removed from the listed regions, and calls to them fail. ids come from the legacy page.

| model       | model id                  | retired    | regions                               |
| ----------- | ------------------------- | ---------- | ------------------------------------- |
| nova sonic  | `amazon.nova-sonic-v1:0`  | 2026-09-14 | ap-northeast-1, eu-north-1, us-east-1 |
| nova canvas | `amazon.nova-canvas-v1:0` | 2026-09-30 | ap-northeast-1, eu-west-1, us-east-1  |
| nova reel   | `amazon.nova-reel-v1:0`   | 2026-09-30 | ap-northeast-1, eu-west-1, us-east-1  |
| nova reel   | `amazon.nova-reel-v1:1`   | 2026-09-30 | us-east-1                             |

model state can differ by region. to check a region, call `ListFoundationModels` and read `modelLifecycle`.
