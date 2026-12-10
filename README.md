# ergo

a working record of what we know about amazon ergo 1.0, an open-weight coding model. it covers what ergo is, how we have run it, what worked, what it cost, and what we still want to try.

amazon released ergo on december 1, 2026. "open-weight" means the trained model files are public. you can call a copy that amazon hosts, or download the files and run ergo on your own gpus, in the cloud or on premises. so far we have run it only on amazon's hosted copy, amazon bedrock. we have not served the downloaded weights yet.

last updated 2026-12-09. dated entries are in [STATUS.md](STATUS.md). raw request and response logs stay in local `runs/` folders, which are not committed; STATUS.md cites them by date.

## part 1: what ergo is

### a text model for software work

ergo reads text and writes text, including code and tool calls. it plans changes, writes and edits code, writes tests, reviews diffs, and reads long logs, traces, and json. it cannot read images. when we ask it to send a picture, the request is rejected.

it always reasons before it answers. that hidden reasoning is billed as output, so a short visible answer can still cost a lot of output tokens. you cannot turn the reasoning off.

### the model in plain terms

| fact               | value                                                                                 | what it means                                                                                                                                                                                         |
| ------------------ | ------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| size               | 1.1 trillion parameters                                                               | parameters are the learned numbers inside the model. more of them usually means more capability and more memory to hold it                                                                            |
| mixture of experts | 256 expert blocks; 8 chosen per token, plus 1 that always runs                        | for each token, a router picks a few experts. only about 55 billion parameters do work per token, so a call costs much less than the full size suggests. all 1.1 trillion still have to sit in memory |
| context window     | 1,048,576 tokens                                                                      | how much text fits in one request. a token is a word piece, about three quarters of a word                                                                                                            |
| maximum output     | 128k tokens                                                                           | the most one reply can contain, reasoning included                                                                                                                                                    |
| knowledge cutoff   | may 2026 per the aws model card; june 2026 per the hugging face card                  | the two cards disagree                                                                                                                                                                                |
| license            | amazon ergo open-weights license; commercial use subject to the acceptable use policy |                                                                                                                                                                                                       |

sources: [hugging face model card](https://huggingface.co/Amazon-FMR/Ergo), [aws bedrock model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html), [aws product page](https://aws.amazon.com/products/ergo/).

amazon reports 74.2% on deepswe, 31.5% on frontierswe v2, and 46.2% on terminal-bench 4.0. we have not reproduced these. `evals/tasks.json` holds our own evaluation tracks, which have no result rows yet.

### the other amazon models we use with it

ergo handles the text work. pictures and search vectors go to other amazon models on bedrock.

| model                      | model id                                   | what it does                                                                        | how we use it                                                                                                                                                                                          |
| -------------------------- | ------------------------------------------ | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| nova pro                   | `us.amazon.nova-pro-v1:0`                  | reads text, images, and video; writes text                                          | judges rendered pose images with a strict pass or fail answer. in the field notes, a composite view with a strict answer passed where a single view with a loose answer misjudged a known good pose    |
| nova lite, nova 2 lite     | see model cards                            | the same inputs as nova pro, cheaper and less capable                               | planned pre-screen for large image batches; it would never give a final pass. not yet used in a logged run                                                                                             |
| nova micro                 | `us.amazon.nova-micro-v1:0`                | text in, text out; the fastest and cheapest nova                                    | short text sorting. on 2026-12-09 it labeled a readme-typo ticket as docs: 25 tokens in, 2 out, 1.4 seconds. the base id `amazon.nova-micro-v1:0` was rejected for on-demand calls; use the us profile |
| titan text embeddings v2   | `amazon.titan-embed-text-v2:0`             | turns text into a vector, a list of numbers where similar text gets similar numbers | finding the right files to put in a prompt. on 2026-12-09 it returned a 1024-number vector for one sentence in 1.9 seconds                                                                             |
| nova multimodal embeddings | `amazon.nova-2-multimodal-embeddings-v1:0` | turns text, images, audio, or video into vectors                                    | not used. it was not in the us-west-2 model list on 2026-12-09                                                                                                                                         |

none of these models draws or edits pictures. every amazon model on bedrock, with retirement dates, is in [footnote 1](#footnote-1-amazon-models-on-bedrock-and-their-retirement-dates).

### use it for

- feature work, refactors, and code migrations that have tests.
- debugging, test generation, and review where the agent can run the check.
- reading and changing a whole repository at once.
- trace, log, and json analysis.

### do not use it for

- judging photos, screenshots, or diagrams.
- merging without review. amazon says its first-try accuracy trails the strongest closed models and recommends checking its work.
- simple, high-volume calls, where the fixed reasoning adds cost and no value.
- general-knowledge or scientific questions that need the strongest model available.

## part 2: what we tried, and what made jobs finish

everything in this part comes from our run logs. we ran all of it on amazon bedrock in us-west-2.

### the work we gave it

- **sign animation jobs.** in our asl sign animation repo, ergo ran as an agent in its own copy of the repo. it chose keyframe timing from reference recordings, fitted the hand path, ran the repo's tests and pose gate, and exported the animation clip. for one finished `goodbye` job, the harness recorded the tests and the pose gate passing.
- **docs jobs.** ergo audited and rewrote the readme of a public repo, then wrote an agent guide. 11 runs cost $1.3567.
- **a three-stage pipeline.** parallel agents wrote scoring heuristics, a context builder, and a joint-range checking script, then generated pose candidates for one sign.
- **one small docs edit, run with and without extra context.** this tested whether pre-loading the right files helps on a tiny task. all six runs, 2 per setup, passed the citation check. the 2 runs without extra context took 4 to 5 turns and cost $0.0076 to $0.0103 each; with extra context, the first 2 took 9 turns at about $0.02 each, and the 2 after a prompt fix took 6 to 7 turns at $0.0083 to $0.0095. extra context gave no gain at that size.

### how it went

the [field notes](docs/bedrock-fleet-field-notes.md) count 13 agent jobs at $0.9018 in model fees. 7 finished, at $0.0195 to $0.0925 each. 6 ended blocked: they hit their turn limit and wrote nothing, at $0.038 to $0.1737 each. blocked jobs tended to cost more than finished ones. a turn is one round of the agent loop: read, act, look at the result.

### what made the difference

**split big files into pieces.** one agent asked to audit a whole readme used 24 turns and wrote nothing. the same work split into three 220-line pieces finished in 5 turns each.

**give it enough output room.** `maxTokens` is the request setting that caps how many tokens a reply may contain, and the cap includes the hidden reasoning. if the cap is too low, ergo spends it all thinking and never gets to the tool call or the code.

| job type            | `maxTokens`      | what happened                                 |
| ------------------- | ---------------- | --------------------------------------------- |
| tool call           | 256              | 7 of 8 parallel workers returned no tool call |
| tool call           | 1024             | works; our floor for any tool call            |
| long code or report | 8,192 and 16,384 | cut off mid-task                              |
| long code or report | 32,768           | a retry finished in 6 turns                   |

**name the files it needs.** when the prompt named the exact files to read, agents stopped wasting turns searching. on the tiny edit above it made no difference.

**let tests decide.** a job counts as done only when the repo's own tests or checks pass. the agent's summary of its own work is not evidence.

**bedrock settings that differ from other models.** bedrock rejects the temperature setting for ergo, so leave it out. there is no reasoning-effort setting. the base model id cannot be called directly; call `us.amazon.ergo-1.0` or `global.amazon.ergo-1.0`.

## part 3: ways to run it, and what each costs

there are two ways to run ergo. the numbers below are not comparable between them. bedrock bills per token used. self-hosting bills per hour while the machine is on, whether or not it is working.

### hosted: amazon bedrock (what we used)

| profile                  | where requests can run                   | input, per 1m tokens | output, per 1m tokens |
| ------------------------ | ---------------------------------------- | -------------------- | --------------------- |
| `global.amazon.ergo-1.0` | routed to any supported region worldwide | $1.00                | $3.00                 |
| `us.amazon.ergo-1.0`     | us regions only                          | $1.10                | $3.30                 |

there is no hourly fee and no cost when idle. our measured costs:

- one hello message: 68 tokens in, 67 out, 841 ms, about $0.0003.
- one tool call at `maxTokens` 1024: about $0.0025.
- the agent jobs above: 2 to 9 cents per finished job.

bedrock's managed retrieval feature, knowledge bases, does not support ergo, so this repo builds its own retrieval.

**planning estimates, not measurements.** [cost and usage projections](docs/cost-and-usage-projections.md) estimates one developer's month of agent calls. it assumes 22 workdays and counts model calls, not prompts typed by a person: one coding task can make 10 to 50 calls. at 20 small calls a day the month costs about $5.32 on `us.amazon.ergo-1.0`. at a stress-test 300 large calls a day it costs about $1,052.70.

### hosted: kiro cli

kiro is an ai coding assistant that can use ergo as its model. the kiro cli lists ergo as `amazon-ergo`, an experimental preview with a 1.2x credit multiplier. the [kiro model table](https://kiro.dev/docs/models/), checked 2026-12-09, marks it experimental and lists it on the paid plans, not the free tier. individual subscribers use the us profile; on the eu profile it is a preview for kiro enterprise organizations and uses global cross-region inference.

```bash
kiro-cli chat --list-models --format json
kiro-cli chat --v3 --model amazon-ergo
```

inside a session, `/model` switches models. do not pass `--effort`, because ergo's reasoning is fixed. a headless run with no tools:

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

### self-hosted: download the weights and run them (not tried yet)

the weights come in three precisions. precision is how many bits store each parameter. fewer bits mean smaller files and less gpu memory, at some cost to accuracy.

| precision | bits per parameter        | repository              | download size |
| --------- | ------------------------- | ----------------------- | ------------- |
| mxfp4     | 4, in shared-scale blocks | `Amazon-FMR/Ergo`       | 626 gb        |
| mxfp8     | 8, in shared-scale blocks | `Amazon-FMR/Ergo-mxfp8` | 1.17 tb       |
| bf16      | 16                        | `Amazon-FMR/Ergo-bf16`  | 2.22 tb       |

the whole file has to fit in gpu memory, so the precision decides the hardware. the model card documents two serving programs, `vllm serve "Amazon-FMR/Ergo"` and `python3 -m sglang.launch_server --model-path "Amazon-FMR/Ergo"`. it gives no minimum gpu setup. we have not tested either.

hardware that should hold the weights, unverified:

| precision | aws machine                                            | gpu memory | on-demand price, us-west-2 |
| --------- | ------------------------------------------------------ | ---------- | -------------------------- |
| mxfp4     | ec2 `p5e.48xlarge`, 8x nvidia h200                     | 1,128 gb   | $63.296 per hour           |
| mxfp4     | sagemaker ai `ml.p5en.48xlarge`, the managed version   | 1,128 gb   | $72.795 per hour           |
| mxfp8     | ec2 `p6-b200.48xlarge`, 8x nvidia b200                 | 1,432 gb   | not priced here            |
| bf16      | p6e-gb200 ultraserver or a supported multi-node layout |            | not priced here            |

the same files run on your own machines if they have that much gpu memory. our local computer does not, so it is a control machine, not an ergo host.

![hourly rent bars: sagemaker $72.80 and ec2 $63.30 per hour, two-hour smokes $145.59 and $126.59](assets/charts/rental-hourly.png)

**what a first test would cost.** a 2-hour smoke test is about $126.59 on the ec2 machine or $145.59 on sagemaker ai, plus storage, data transfer, and bedrock token charges for the comparison runs. a sagemaker ai real-time endpoint bills every hour it is up, idle or not, so we delete the endpoint and its configuration, or terminate the instance, in the same run. for repeated occasional runs we would first check asynchronous inference, which can scale to zero. sagemaker serverless inference cannot run ergo: it has a 6 gb memory limit and no gpus.

**what blocks the in-between option.** bedrock custom model import would let us upload the weights and pay bedrock per token. it caps text models at 200 gb, and the smallest weights are 626 gb, so it is out for now.

the plan, when we try it: run the same tasks on sagemaker ai first, then ec2 if quota, container support, or memory fit blocks it. record startup time, serving speed, and cost next to the bedrock rows. roadmap: [agent toolbox roadmap](docs/agent-toolbox-roadmap.md#cost-projections-and-teardown).

### fine-tuning (not tried, and out of budget)

aws confirms ergo can be fine-tuned on sagemaker ai and publishes a lora recipe. lora trains a small add-on instead of changing all 1.1 trillion parameters. the recipe uses 4 `ml.p6-b200.48xlarge` nodes (32 b200 gpus), bf16 base weights, 16,384-token training examples, and 2 passes over the data. it costs about $524.09 per hour, so $100 buys about 11 minutes, which is not a useful run. the serverless customization table does not list ergo. before any fine-tune we would try better prompts and retrieval, then validate the recipe and dataset locally.

## part 4: what we want to try, and what we cannot

### next

1. the paid bedrock study: 12 real tasks in python, typescript, and rust, each with and without tailored context. it waits on 2 typescript tasks that fail the qualification gate ([study plan](docs/ergo-experiment-plan.md), [protocol](docs/ergo-study-protocol.md)).
2. the first self-hosted smoke test on mxfp4 weights, as planned above.
3. the same tasks on bedrock and on the self-hosted copy, with identical context, so cost and quality compare directly.
4. more measurements of piece size and `maxTokens`. the split-file result above rests on one comparison.
5. raw bedrock calls against a hosted agent runtime, to see whether the runtime changes token cost.

### what we wish we could do

- **send it images.** ergo reads text only, so every picture goes to nova pro.
- **turn reasoning down for simple calls.** the reasoning is fixed and billed as output.
- **set temperature on bedrock.** the setting is rejected.
- **import the weights into bedrock.** the 200 gb import limit is below the 626 gb weights.
- **use bedrock knowledge bases.** they do not support ergo.
- **fine-tune on a small budget.** the official recipe runs about $524 per hour.

## part 5: checks, logs, and deeper docs

### checks

```bash
bin/check
bin/install-hooks
```

`bin/check` runs ruff formatting, ruff lint, pytest, shellcheck, and shfmt. `bin/install-hooks` installs the tracked pre-push hook into this repository's git directory only and leaves any global hooks path alone. there is no hosted ci.

a local probe, using only the python standard library, checks that kiro lists ergo and sends one fixed prompt with no tools. it does not call aws or read credentials.

```bash
python3 -m ergo_lab models
python3 -m ergo_lab smoke
```

`smoke` prints the exit code, elapsed time, stdout, and stderr as json. it returns 1 when the model command fails and 2 when the probe itself fails.

### evaluation tracks

`evals/tasks.json` defines three tracks: a small fixture test on bedrock, the self-hosted smoke test on mxfp4 weights, and a real-task comparison of the two. the fixture test proves the pipeline works end to end: retrieval, prompt building, patch application, verification, and result rows. it says nothing about model quality. there are no non-ergo model arms in this repo.

### ember workshop

the december 17 ember workshop stays meta-only. ergo may help behind the scenes with lab-pack tests, trace checks, and code review. it does not judge the comparison images, generate art, or become an attendee prerequisite.

### docs

- [bedrock fleet field notes](docs/bedrock-fleet-field-notes.md): every measured bedrock number, with the run folders behind it.
- [cost and usage projections](docs/cost-and-usage-projections.md): monthly bedrock estimates, hosting and training scenarios, teardown.
- [agent toolbox roadmap](docs/agent-toolbox-roadmap.md): serving paths, retrieval, phases and gates.
- [rag evaluation plan](docs/rag-eval-plan.md): fixture test, self-hosted smoke, and comparison design.
- [100-dollar study](docs/ergo-experiment-plan.md) and [study protocol](docs/ergo-study-protocol.md): the planned bedrock study.
- [dispatch plan](docs/ergo-dispatch-plan.md) and [blog plan](docs/ergo-blog-plan.md): who does what, and the write-up outline.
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

state can differ by region. nova canvas and nova reel still have cards in the index, so they may be active in other regions. to check your region, call `ListFoundationModels` and read `modelLifecycle`.

**not in the current aws listing:** nova premier, titan text express, titan text lite, titan text premier, and titan image generator. we cannot tell whether they were retired or renamed. our field notes name nova premier as a second image judge for disagreements, so treat that step as unavailable until a model card returns.

**other providers retiring soon,** for example: claude opus 4.1 on 2027-01-08, llama 4 maverick and scout on 2027-03-30, and claude sonnet 4.5 on 2027-04-08. the legacy page has the full list.

## footnote 2: promotional credits and bedrock models

these are aws promotional credits, not aws activate credits. we found no official list of the bedrock models they cover.

- promotional credits pay eligible aws service charges under the [aws promotional credit terms](https://aws.amazon.com/awscredits/). the [pioneer credits](https://aws.amazon.com/pioneer-credits/) page says aws marketplace purchases are not eligible and that credits work on amazon bedrock.
- some third-party bedrock models bill through aws marketplace, so promotional credits may not cover them. aws re:post threads describe this split, on [bedrock credits](https://repost.aws/questions/QULMmXNMRwRvGSYm6OGt6e3Q/aws-credits-for-bedrock) and on [claude opus 4.5 billed under marketplace](https://repost.aws/questions/QUrl2nATrQRWi1g2CV5ra5eA/claude-opus-4-5-is-being-billed-under-aws-marketplace). we could read only search snippets of those threads, so treat them as unverified user reports.
- activate credits are the stated exception. the [activate terms](https://aws.amazon.com/activate/terms/) let them pay marketplace charges for third-party bedrock models.
- the ergo model card lists its terms as "your existing aws agreement, including aws service terms". our guess, not an aws statement, is that promotional credits cover ergo, nova, and titan. we have not tested it.

to check a model: make one small call, then open the bills page in the billing console and see whether the charge sits under amazon bedrock or aws marketplace.
