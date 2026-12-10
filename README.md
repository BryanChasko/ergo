# Getting to Know the Amazon Ergo Open-Weight Coding Model

amazon ergo 1.0 is a text-only coding model that amazon released on december 1, 2026. the trained model files (the weights) are public, so ergo can run in three places: amazon bedrock, aws gpu machines, or local hardware. this page covers what ergo is, which jobs finished and which stalled, and what each way of running it costs. measured numbers come from our bedrock run logs. everything else is labeled as an estimate or an untested plan.

## part 1: what ergo is

### a text model for software work

ergo reads and writes text, code, and tool calls. typical jobs: plan a change, edit code, write tests, review a diff, read long logs, traces, and json. ergo cannot read images. bedrock rejects any request that includes one.

ergo reasons before every answer. that hidden reasoning counts as output tokens and is billed as output, so a two-line answer can carry thousands of billed tokens. the reasoning cannot be turned off or turned down.

### the model in plain terms

| fact               | value                                                                                 | what it means                                                                                                                                                                                        |
| ------------------ | ------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| size               | 1.1 trillion parameters                                                               | parameters are the learned numbers inside a model. more parameters usually means more capability and more memory                                                                                     |
| mixture of experts | 256 expert blocks; 8 chosen per token, plus 1 that always runs                        | a router sends each token to a few experts, so only about 55 billion parameters work per token. compute per token is far below the full size, but all 1.1 trillion parameters must sit in gpu memory |
| context window     | 1,048,576 tokens                                                                      | the most text one request can hold. a token is a word piece, about three quarters of a word                                                                                                          |
| maximum output     | 128k tokens                                                                           | the longest single reply, reasoning included                                                                                                                                                         |
| knowledge cutoff   | may 2026 per the aws model card; june 2026 per the hugging face card                  | the two cards disagree                                                                                                                                                                               |
| license            | amazon ergo open-weights license; commercial use subject to the acceptable use policy |                                                                                                                                                                                                      |

sources: [hugging face model card](https://huggingface.co/Amazon-FMR/Ergo), [aws bedrock model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html), [aws product page](https://aws.amazon.com/products/ergo/).

amazon reports 74.2% on deepswe, 31.5% on frontierswe v2, and 46.2% on terminal-bench 4.0. these scores are not reproduced here; `evals/tasks.json` defines local evaluation tracks with no result rows yet.

### companion amazon models

ergo does the text work. pictures and search vectors go to other amazon models on bedrock.

| model                      | model id                                   | what the model does                                                                 | role here                                                                                                                                                                                           |
| -------------------------- | ------------------------------------------ | ----------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| nova pro                   | `us.amazon.nova-pro-v1:0`                  | reads text, images, and video; writes text                                          | judges rendered pose images with a strict pass or fail answer. in the field notes, a composite view with a strict answer passed where a single view with a loose answer misjudged a known good pose |
| nova lite, nova 2 lite     | see model cards                            | same inputs as nova pro, cheaper and less capable                                   | planned pre-screen for large image batches, never the final pass. no logged run yet                                                                                                                 |
| nova micro                 | `us.amazon.nova-micro-v1:0`                | text in, text out; the fastest and cheapest nova                                    | short text sorting. on 2026-12-09 nova micro labeled a readme-typo ticket as docs: 25 tokens in, 2 out, 1.4 seconds. the base id `amazon.nova-micro-v1:0` is rejected for on-demand calls           |
| titan text embeddings v2   | `amazon.titan-embed-text-v2:0`             | turns text into a vector, a list of numbers where similar text gets similar numbers | picks which files go into a prompt. on 2026-12-09 titan returned a 1024-number vector for one sentence in 1.9 seconds                                                                               |
| nova multimodal embeddings | `amazon.nova-2-multimodal-embeddings-v1:0` | turns text, images, audio, or video into vectors                                    | not used. missing from the us-west-2 model list on 2026-12-09                                                                                                                                       |

none of these models draws or edits pictures. [footnote 1](#footnote-1-amazon-models-on-bedrock-and-their-retirement-dates) lists every amazon model on bedrock with retirement dates.

### good fits

- feature work, refactors, and code migrations backed by tests.
- debugging, test generation, and review where the agent runs the check itself.
- reading and changing a whole repository in one context window.
- trace, log, and json analysis.

### poor fits

- photos, screenshots, or diagrams.
- merges without review. amazon says ergo's first-try accuracy trails the strongest closed models and recommends verifying its output.
- simple, high-volume calls, where the fixed reasoning adds cost and no value.
- general-knowledge or scientific questions that need the strongest available model.

## part 2: jobs we ran, and what made them finish

all runs in this part used amazon bedrock in us-west-2. a turn is one round of the agent loop: read, act, check the result.

### the jobs

- **sign animation.** in an asl sign animation repo, ergo worked as an agent in a separate copy of the repo. each job chose keyframe timing from reference recordings, fitted the hand path, ran the repo tests and pose gate, and exported the animation clip. one finished `goodbye` job passed the tests and the pose gate, as recorded by the harness.
- **docs.** ergo audited and rewrote a public repo readme, then wrote an agent guide. 11 runs cost $1.3567.
- **a three-stage pipeline.** parallel agents wrote scoring heuristics, a context builder, and a joint-range checking script, then generated pose candidates for one sign.
- **one small docs edit, with and without extra context.** this tested whether pre-loading the right files helps a tiny task. all six runs, 2 per setup, passed the citation check. without extra context: 4 to 5 turns, $0.0076 to $0.0103 each. with extra context: 9 turns at about $0.02 each, then 6 to 7 turns at $0.0083 to $0.0095 after a prompt fix. extra context gave no gain at this size.

### results

13 agent jobs cost $0.9018 in model fees ([field notes](docs/bedrock-fleet-field-notes.md)). 7 finished, at $0.0195 to $0.0925 each. 6 ended blocked: each hit its turn limit and wrote nothing, at $0.038 to $0.1737 each. blocked jobs tended to cost more than finished ones.

### what made jobs finish

**split big files.** one agent asked to audit a whole readme used 24 turns and wrote nothing. the same audit split into three 220-line pieces finished in 5 turns per piece.

**leave enough output room.** `maxTokens` is the request setting that caps the tokens in one reply, and the cap includes the hidden reasoning. a low cap lets ergo spend the whole budget reasoning, so the tool call or code never arrives.

| job type            | `maxTokens`      | result                                        |
| ------------------- | ---------------- | --------------------------------------------- |
| tool call           | 256              | 7 of 8 parallel workers returned no tool call |
| tool call           | 1024             | works; the floor for any tool call            |
| long code or report | 8,192 and 16,384 | cut off mid-task                              |
| long code or report | 32,768           | a retry finished in 6 turns                   |

**name the files.** prompts that listed the exact files to read stopped agents from spending turns on search. on the tiny edit above, naming files made no difference.

**let tests decide.** a job counts as done only when the repo's own tests or checks pass. an agent's summary of its own work is not evidence.

**bedrock settings that differ from other models.** bedrock rejects the temperature setting for ergo. ergo has no reasoning-effort setting. the base model id is not callable; use `us.amazon.ergo-1.0` or `global.amazon.ergo-1.0`.

## part 3: ways to run ergo, and what each costs

| path                                 | where ergo runs         | how billing works                             | status here                  |
| ------------------------------------ | ----------------------- | --------------------------------------------- | ---------------------------- |
| aws serverless: amazon bedrock       | amazon's hosted copy    | per token; nothing when idle                  | measured                     |
| subscription: kiro cli               | kiro's service          | kiro credits from a monthly plan              | used, not costed             |
| aws self-hosted: ec2 or sagemaker ai | rented aws gpu machines | per hour while the machine runs, idle or busy | planning math only           |
| local self-hosted                    | gpus on owned hardware  | hardware and power                            | not possible on our hardware |
| trainable: sagemaker ai lora         | rented aws gpu cluster  | per hour of training                          | planning math only           |

per-token and per-hour prices do not compare directly. a per-hour machine costs the same whether ergo handles one request or a thousand.

### aws serverless: amazon bedrock

| profile                  | where requests run             | input, per 1m tokens | output, per 1m tokens |
| ------------------------ | ------------------------------ | -------------------- | --------------------- |
| `global.amazon.ergo-1.0` | any supported region worldwide | $1.00                | $3.00                 |
| `us.amazon.ergo-1.0`     | us regions only                | $1.10                | $3.30                 |

bedrock has no gpu sizing and no hourly charge. measured costs:

- one hello message: 68 tokens in, 67 out, 841 ms, about $0.0003.
- one tool call at `maxTokens` 1024: about $0.0025.
- finished agent jobs: 2 to 9 cents each.

bedrock knowledge bases, the managed retrieval feature, does not support ergo. this repo builds its own retrieval.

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

bf16 needs a p6e-gb200 ultraserver or a multi-node layout. none of these fits has been tested, and the model card names no minimum gpu setup. the card documents two serving programs, `vllm serve "Amazon-FMR/Ergo"` and `python3 -m sglang.launch_server --model-path "Amazon-FMR/Ergo"`. neither has run here.

on-demand prices in us-west-2, for the mxfp4 node:

| machine                                            | per hour | 2-hour smoke test | minutes per $100 |
| -------------------------------------------------- | -------- | ----------------- | ---------------- |
| ec2 `p5e.48xlarge`                                 | $63.296  | $126.59           | about 94.8       |
| sagemaker ai `ml.p5en.48xlarge` (managed endpoint) | $72.795  | $145.59           | about 82.4       |

![hourly rent bars: sagemaker $72.80 and ec2 $63.30 per hour, two-hour smokes $145.59 and $126.59](assets/charts/rental-hourly.png)

these prices exclude storage, data transfer, and the bedrock token fees for comparison runs. a sagemaker ai real-time endpoint bills every hour it exists, idle or busy, so each test run deletes the endpoint and its configuration, or terminates the ec2 instance, before it ends. for occasional repeated runs, asynchronous inference can scale to zero and is the first thing to check. sagemaker serverless inference cannot run ergo: 6 gb memory limit, no gpus.

bedrock custom model import would upload the weights to bedrock and bill per token instead of per hour. the import caps text models at 200 gb, below the 626 gb mxfp4 weights, so this path is blocked. its pricing is not checked here.

planned first test: the same tasks on sagemaker ai, then ec2 if quota, container support, or memory fit blocks sagemaker. startup time, serving speed, and cost get recorded next to the bedrock rows ([roadmap](docs/agent-toolbox-roadmap.md#cost-projections-and-teardown)).

### local self-hosted

the same files run on owned hardware with enough gpu memory. the smallest weights, 626 gb, need more than four 141 gb h200 cards before any headroom, so a single workstation or personal machine cannot hold ergo. our local machine runs scripts and checks and sends model calls to bedrock.

### trainable: sagemaker ai lora

aws confirms ergo can be fine-tuned on sagemaker ai and publishes a lora recipe. lora trains a small add-on layer instead of changing all 1.1 trillion parameters. the recipe uses 4 `ml.p6-b200.48xlarge` nodes (32 b200 gpus), bf16 base weights, 16,384-token training examples, and 2 passes over the data. the cluster costs about $524.09 an hour, so $100 covers about 11.4 minutes, far short of a useful run. serverless customization does not list ergo. better prompts and retrieval come first, then a local check of the recipe and dataset.

## part 4: plans and limits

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
- **no bedrock import.** the 200 gb import limit is below the 626 gb weights.
- **no bedrock knowledge bases.** they do not support ergo.
- **no small-budget fine-tune.** the official recipe runs about $524 an hour.

## part 5: checks and docs

### checks

```bash
bin/check
bin/install-hooks
```

`bin/check` runs ruff formatting, ruff lint, pytest, shellcheck, and shfmt. `bin/install-hooks` installs the tracked pre-push hook into this repository's git directory only and leaves any global hooks path alone. there is no hosted ci.

a standard-library probe checks that kiro lists ergo and sends one fixed prompt with no tools. the probe makes no aws call and reads no credentials.

```bash
python3 -m ergo_lab models
python3 -m ergo_lab smoke
```

`smoke` prints the exit code, elapsed time, stdout, and stderr as json. it returns 1 when the model command fails and 2 when the probe fails.

### evaluation tracks

`evals/tasks.json` defines three tracks: a small fixture test on bedrock, the aws self-hosted smoke test on mxfp4 weights, and a task comparison of the two. the fixture test checks the pipeline end to end: retrieval, prompt building, patch application, verification, and result rows. the fixture test does not measure model quality. no non-ergo model is compared here.

### ember workshop

the december 17 ember workshop stays meta-only. ergo can help behind the scenes with lab-pack tests, trace checks, and code review. ergo does not judge the comparison images, generate art, or become an attendee prerequisite.

### docs

- [bedrock fleet field notes](docs/bedrock-fleet-field-notes.md): every measured bedrock number.
- [cost and usage projections](docs/cost-and-usage-projections.md): monthly bedrock estimates, hosting and training scenarios, teardown.
- [agent toolbox roadmap](docs/agent-toolbox-roadmap.md): serving paths, retrieval, phases and gates.
- [rag evaluation plan](docs/rag-eval-plan.md): fixture test, self-hosted smoke, and comparison design.
- [100-dollar study](docs/ergo-experiment-plan.md) and [study protocol](docs/ergo-study-protocol.md): the planned bedrock study.
- [dispatch plan](docs/ergo-dispatch-plan.md) and [blog plan](docs/ergo-blog-plan.md): roles and the write-up outline.
- [STATUS.md](STATUS.md): dated results and open gaps.

## footnote 1: amazon models on bedrock and their retirement dates

checked 2026-12-05 against the aws [models at a glance](https://docs.aws.amazon.com/bedrock/latest/userguide/model-cards.html) index, each model card, and the [model lifecycle (legacy)](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle-legacy.html) page.

a bedrock model is in one of three states. active models work normally. legacy models are scheduled to retire: for models launched before september 7, 2026, a model stays legacy at least 6 months before its retirement date. retired (end-of-life) models are removed, and calls to them fail. "no sooner than" is the earliest possible retirement, not a scheduled one. on the date checked, no active amazon model had an announced retirement date.

**active**

| model                          | model id                                                     | does                                                       | launched   | retirement                                                                               |
| ------------------------------ | ------------------------------------------------------------ | ---------------------------------------------------------- | ---------- | ---------------------------------------------------------------------------------------- |
| ergo 1.0                       | profiles `us.amazon.ergo-1.0`, `global.amazon.ergo-1.0`      | text to text, agentic coding                               | 2026-12-01 | none announced; at least 45 days notice promised                                         |
| nova pro                       | `amazon.nova-pro-v1:0`; us profile `us.amazon.nova-pro-v1:0` | text, image, video to text; 300k context                   | 2024-12-05 | none announced                                                                           |
| nova lite                      | see model card                                               | text, image, video to text; 300k context                   | 2024-12-05 | none announced                                                                           |
| nova micro                     | `amazon.nova-micro-v1:0`                                     | text to text; 128k context                                 | 2024-12-05 | none announced                                                                           |
| nova 2 lite                    | see model card                                               | text, image, video to text; 1m context; optional reasoning | 2025-12-02 | none announced; no sooner than 2026-12-02                                                |
| nova multimodal embeddings     | `amazon.nova-2-multimodal-embeddings-v1:0`                   | text, image, audio, video to vector                        | 2025-10-28 | none announced; no sooner than 2026-10-28. missing from the us-west-2 list on 2026-12-09 |
| nova 2 sonic                   | see model card                                               | speech to speech                                           | 2025-12-02 | none announced; no sooner than 2026-12-02                                                |
| nova 2.5 sonic                 | see model card                                               | speech to speech, with tool calling                        | 2026-10-05 | none announced; no sooner than 2027-10-05                                                |
| titan text embeddings v2       | `amazon.titan-embed-text-v2:0`                               | text to vector; 8k context                                 | 2024-04-30 | none announced                                                                           |
| titan embeddings g1 - text     | `amazon.titan-embed-text-v1`                                 | text to vector; 8k context                                 | 2023-09-28 | none announced                                                                           |
| titan embeddings g1 - text v2  | `amazon.titan-embed-g1-text-02`                              | text to vector; 8k context                                 | not given  | none announced                                                                           |
| titan multimodal embeddings g1 | `amazon.titan-embed-image-v1`                                | text and image to vector                                   | 2023-11-29 | none announced                                                                           |

**retired** (removed from the listed regions; ids from the legacy page)

| model       | model id                  | legacy from | retired    | regions                               |
| ----------- | ------------------------- | ----------- | ---------- | ------------------------------------- |
| nova sonic  | `amazon.nova-sonic-v1:0`  | 2026-03-13  | 2026-09-14 | ap-northeast-1, eu-north-1, us-east-1 |
| nova canvas | `amazon.nova-canvas-v1:0` | 2026-03-30  | 2026-09-30 | ap-northeast-1, eu-west-1, us-east-1  |
| nova reel   | `amazon.nova-reel-v1:0`   | 2026-03-30  | 2026-09-30 | ap-northeast-1, eu-west-1, us-east-1  |
| nova reel   | `amazon.nova-reel-v1:1`   | 2026-03-30  | 2026-09-30 | us-east-1                             |

state can differ by region. nova canvas and nova reel still have cards in the index, so they may be active in other regions. to check a region, call `ListFoundationModels` and read `modelLifecycle`.

**not in the current aws listing:** nova premier, titan text express, titan text lite, titan text premier, and titan image generator. the listing does not say whether they were retired or renamed. the field notes name nova premier as a second image judge for disagreements; treat that step as unavailable until a model card returns.

**other providers retiring soon,** for example: claude opus 4.1 on 2027-01-08, llama 4 maverick and scout on 2027-03-30, and claude sonnet 4.5 on 2027-04-08. the legacy page has the full list.

## footnote 2: promotional credits and bedrock models

these are aws promotional credits, not aws activate credits. no official list of the bedrock models they cover turned up.

- promotional credits pay eligible aws service charges under the [aws promotional credit terms](https://aws.amazon.com/awscredits/). the [pioneer credits](https://aws.amazon.com/pioneer-credits/) page excludes aws marketplace purchases and says credits work on amazon bedrock.
- some third-party bedrock models bill through aws marketplace, so promotional credits may not cover them. aws re:post threads describe this split, on [bedrock credits](https://repost.aws/questions/QULMmXNMRwRvGSYm6OGt6e3Q/aws-credits-for-bedrock) and on [claude opus 4.5 billed under marketplace](https://repost.aws/questions/QUrl2nATrQRWi1g2CV5ra5eA/claude-opus-4-5-is-being-billed-under-aws-marketplace). only search snippets of those threads were readable, so treat them as unverified user reports.
- activate credits are the stated exception. the [activate terms](https://aws.amazon.com/activate/terms/) let them pay marketplace charges for third-party bedrock models.
- the ergo model card lists its terms as "your existing aws agreement, including aws service terms". a guess, not an aws statement: promotional credits cover ergo, nova, and titan. untested.

to check a model: make one small call, then open the bills page in the billing console and see whether the charge sits under amazon bedrock or aws marketplace.
