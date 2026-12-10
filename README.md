# ergo

a living record of what we know about amazon ergo: what we have measured, what we tried, what we want to try next, and what we wish we could try. amazon ergo is a text-only language model from amazon, released december 1, 2026. you can call it as a hosted model on amazon bedrock, or download the weights and host it yourself. this repo tracks both.

last updated 2026-12-05. dated entries and raw run logs are in [STATUS.md](STATUS.md) and `runs/`. when a claim here changes, change it here and say why in STATUS.md.

## what we know

measured here, from our own run logs:

- bedrock calls work on `us.amazon.ergo-1.0` and `global.amazon.ergo-1.0`. the base model id is not callable.
- 13 agent runs cost $0.9018 in model fees. finished runs cost 2 to 9 cents. details below.
- the output budget (`maxTokens`) decides whether a call returns anything: 256 failed 7 of 8 parallel tool-call workers.
- splitting work into shards beat whole-file work in the one case we compared.
- ergo rejects image blocks and the temperature field.

taken from amazon's documentation, not yet checked by us:

- the benchmark scores and the model specs below.
- the vllm and sglang serving commands.
- the sagemaker lora recipe and its cost.

### cost: bedrock against self-hosting

|              | bedrock                                                                                             | self-host                                                                                                                             |
| ------------ | --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| price        | $1.00 in / $3.00 out per 1m tokens (`global.amazon.ergo-1.0`); $1.10 / $3.30 (`us.amazon.ergo-1.0`) | ec2 `p5e.48xlarge` (8x h200, 1,128 gb) $63.296/hr; sagemaker `ml.p5en.48xlarge` $72.795/hr (us-west-2 on-demand)                      |
| 2-hour smoke | metered tokens only                                                                                 | about $126.59 ec2, $145.59 sagemaker, plus storage, transfer, and bedrock token charges                                               |
| fine-tune    | none run here; aws documents sagemaker only                                                         | sft lora on 4 `ml.p6-b200.48xlarge` nodes (32 b200), bf16, 16,384 sequence, 2 epochs: about $524.09/hr, so $100 buys about 11 minutes |
| status       | measured in this repo                                                                               | not tested here; vllm and sglang commands are from the model card                                                                     |

arithmetic, not a measurement: one ec2 hour at $63.296 equals about 21 million output tokens at the global bedrock rate.

## the model

open-weights, text-only mixture-of-experts model for software engineering and agentic work, released by amazon frontier model research on december 1, 2026.

| fact                 | value                                                                                 |
| -------------------- | ------------------------------------------------------------------------------------- |
| parameters           | 1.1t total, 55b active per token                                                      |
| experts              | 256 routed, 8 active, plus 1 shared                                                   |
| context / max output | 1,048,576 / 128k tokens                                                               |
| reasoning            | fixed, always on; thinking tokens bill as output                                      |
| input                | text only; an image block is rejected                                                 |
| license              | amazon ergo open-weights license; commercial use subject to the acceptable use policy |
| knowledge cutoff     | may 2026 (aws model card)                                                             |

sources: [model card](https://huggingface.co/Amazon-FMR/Ergo), [aws product page](https://aws.amazon.com/products/ergo/), [kiro model table](https://kiro.dev/docs/models/).

## what bedrock cost and where runs got blocked

13 agent runs: 187 turns, $0.9018. 7 finished at $0.0195 to $0.0925 each. 6 ended blocked and delivered nothing, at $0.038 to $0.1737 each. blocked runs tended to cost more than finished ones and delivered nothing; the cost ranges overlap.

- an unsharded whole-file audit wrote nothing in 24 turns. the same work split into three 220-line shards finished in 5 turns each.
- `maxTokens` 256 failed 7 of 8 parallel tool-call workers (output capped, no tool call). 1024 is the floor for tool calls. long code needs 16,384 or more; truncation appeared at 8,192 and at 16,384, and a retry that doubled to 32,768 finished in 6 turns.
- images go to a separate vision model (`us.amazon.nova-pro-v1:0` is the default judge). ergo does not judge pixels.
- the temperature field is rejected. omit it.
- the base model id is not directly callable; use an inference profile. bedrock lists knowledge bases as unsupported, so retrieval stays in this repository.

full tables, run folders, and the fleet rules: [bedrock ergo fleet field notes](docs/bedrock-fleet-field-notes.md).

## what we tried

| date       | what                                                                          | result                                                                                                                                                                                        |
| ---------- | ----------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-12-04 | docs fleets: audit and rewrite a public readme, 11 agent runs                 | $1.3567; one whole-file agent wrote nothing in 24 turns; three 220-line shards finished in 5 turns each                                                                                       |
| 2026-12-04 | workflow w1: three agents in parallel with staged `.ergo/` context            | heuristic cards finished in 3 turns; the context builder hit its 10-turn cap; joint-range stopped at 16,384 tokens, and a retry with the error fed back and 32,768 tokens finished in 6 turns |
| 2026-12-05 | exp1: one small docs task, 2 runs per arm, with and without staged context    | all six runs passed the citation check; staging gave no gain on a task this small                                                                                                             |
| 2026-12-05 | vision arm: composite image with a strict pass/fail schema, on a vision model | passed; a single view with a loose schema misjudged a known good pose                                                                                                                         |
| 2026-12-05 | bedrock hello smoke and tool-use judge calls                                  | about $0.0003 and $0.0025 per call; forced tool use returns a tool block                                                                                                                      |

we have not downloaded the weights, started a sagemaker endpoint, rented an ec2 gpu node, or run any training. bedrock is the only path we have used.

## what we want to try

1. the paid 100-dollar bedrock study across 12 qualified tasks. it is blocked until all 12 pass the offline qualification gate ([study plan](docs/ergo-experiment-plan.md), [protocol](docs/ergo-study-protocol.md)).
2. a controlled comparison: bedrock against a self-hosted endpoint, same context, same tasks.
3. the open-weight smoke on `Amazon-FMR/Ergo` mxfp4, on a sagemaker real-time endpoint first, ec2 as the fallback.
4. asynchronous inference with scale-to-zero for recurring runs, so nothing bills while idle.
5. more shard-size and `maxTokens` measurements, since we have one comparison so far.
6. raw bedrock calls against a hosted agent runtime, to see whether the runtime changes token cost.
7. prompt optimization and retrieval, then local recipe and dataset validation, before any fine-tune.

## what we wish we could try

- send it images. ergo is text-only, so a second model judges every picture.
- turn reasoning off or down for simple, high-volume calls. it is fixed, and thinking tokens bill as output.
- set temperature or other sampler settings on bedrock. the field is rejected.
- import the weights into bedrock. custom model import caps text models at 200 gb and the smallest weights are 626 gb.
- use bedrock knowledge bases. the model card lists them as unsupported, so retrieval stays in this repo.
- fine-tune on a hobby budget. training is a separate job from hosting, and the official lora recipe (bf16 base weights, 4 nodes) costs about $524.09 an hour, so $100 buys about 11 minutes.
- fine-tune through serverless customization. the sequence-length table does not list ergo.

## what self-hosting needs

| precision | repository              | download |
| --------- | ----------------------- | -------- |
| mxfp4     | `Amazon-FMR/Ergo`       | 626 gb   |
| mxfp8     | `Amazon-FMR/Ergo-mxfp8` | 1.17 tb  |
| bf16      | `Amazon-FMR/Ergo-bf16`  | 2.22 tb  |

| use           | ec2 candidate                                          |
| ------------- | ------------------------------------------------------ |
| mxfp4 serving | `p5e.48xlarge`, 8x h200, 1,128 gb                      |
| mxfp8         | `p6-b200.48xlarge`, 8x blackwell, 1,432 gb             |
| bf16          | p6e-gb200 ultraserver or a supported multi-node layout |

the model card documents `vllm serve "Amazon-FMR/Ergo"` and `python3 -m sglang.launch_server --model-path "Amazon-FMR/Ergo"`. neither is tested here, and the card gives no minimum gpu configuration. the candidates above are weight-fit guesses, not validated recipes. the local computer is a control plane, not an ergo host.

- bedrock custom model import is ruled out: 200 gb text limit against 626 gb of mxfp4 weights.
- bedrock marketplace does not list ergo.
- open weights are the first milestone after the hosted fixture hello world. first candidate: a sagemaker ai real-time endpoint (large model inference container, vllm). container support for ergo is unverified. fallback: a bounded ec2 node with vllm or sglang if quota, container support, or instance fit blocks the managed path. self-hosting is one option, not the goal: run the same fixtures and record startup, serving metrics, and cost.
- a real-time endpoint bills while `InService`, idle or not. no endpoint is left running between evaluation runs: delete the endpoint and endpoint configuration, or terminate the instance, in the same run. for recurring sporadic runs, preflight asynchronous inference with scale-to-zero. serverless inference is out: 6 gb memory limit, no gpu.
- customization: aws confirms that ergo can be customized on sagemaker ai and ships an official sft lora recipe. prompt optimization and retrieval first, then local recipe and dataset validation. serverless customization is unverified because the sequence-length table omits ergo. the [100-dollar study](docs/ergo-experiment-plan.md) keeps gpu training out of scope.

cost tables and the teardown contract: [roadmap](docs/agent-toolbox-roadmap.md#cost-projections-and-teardown).

## the other amazon models in this stack

ergo reads and writes text. everything else goes to a different amazon model on bedrock. the names matter, because each does a different job.

| job                                         | model                      | model id                                                 | takes in                  | gives back | in our logs                                                                                       |
| ------------------------------------------- | -------------------------- | -------------------------------------------------------- | ------------------------- | ---------- | ------------------------------------------------------------------------------------------------- |
| judge pictures (default)                    | nova pro                   | `us.amazon.nova-pro-v1:0`                                | text, image, video        | text       | yes: default pose judge ([field notes](docs/bedrock-fleet-field-notes.md#first-party-judge-pick)) |
| pre-screen pictures in bulk                 | nova lite, nova 2 lite     | `us.amazon.nova-lite-v1:0`, `us.amazon.nova-2-lite-v1:0` | text, image, video        | text       | named in the field notes; filters only, never clears a sign                                       |
| cheap text triage                           | nova micro                 | see model card                                           | text only                 | text       | no logged run in this repo yet                                                                    |
| embeddings for retrieval text               | titan text embeddings v2   | `amazon.titan-embed-text-v2:0`                           | text                      | vector     | no logged run in this repo yet                                                                    |
| embeddings across text, image, audio, video | nova multimodal embeddings | `amazon.nova-2-multimodal-embeddings-v1:0`               | text, image, audio, video | vector     | not used                                                                                          |

nova micro cannot see images. send it text only. nova pro, nova lite, and nova 2 lite take images and video but return only text, so none of them draws or edits pictures.

the full list of amazon models, with launch and end-of-life dates, is in the [first footnote](#footnote-1-amazon-models-on-bedrock-and-their-end-of-life-dates).

## when to use it

- feature work, refactors, and code migrations that have tests.
- debugging, test generation, and review where the agent can run the check.
- repository-scale reading and changes that benefit from the 1m-token context.
- trace, log, and json analysis where the input is text.
- building and checking workshop tooling, fixtures, and replay paths.

amazon reports 74.2% on deepswe, 31.5% on frontierswe v2, and 46.2% on terminal-bench 4.0. treat these as vendor-reported results until the local evaluation in `evals/tasks.json` produces its own rows.

## when not to

- judging photos, screenshots, or diagrams. this release cannot read them.
- unreviewed merges. amazon says first-attempt accuracy trails the strongest closed models and recommends self-verification.
- simple, high-volume calls where fixed reasoning adds output tokens without adding value.
- general-knowledge or scientific-reasoning work that needs the strongest available model.
- claims about the ember workshop. the workshop evidence and cookbooks stay meta-only.

## try it in kiro cli

the local cli reports the exact model id as `amazon-ergo`, with a 1,000,000-token context and a 1.2x credit multiplier.

```bash
kiro-cli chat --list-models --format json
kiro-cli chat --v3 --model amazon-ergo
```

inside an interactive session, `/model` selects the model and `/model fallback` controls fallback. kiro lists ergo as experimental, us-only, and unavailable on the free tier. do not pass `--effort` for ergo; its reasoning effort is fixed.

for a headless run with no tools:

```bash
kiro-cli chat --v3 --no-interactive --model amazon-ergo \
  --trust-tools= "Reply with exactly: ergo-ok"
```

for a read-only review, trust only the read tools:

```bash
kiro-cli chat --v3 --no-interactive --model amazon-ergo \
  --trust-tools=read_file,grep_search "Review this repository for defects. Do not edit."
```

headless syntax: [kiro headless documentation](https://kiro.dev/docs/cli/headless/).

## local probe

the probe uses only the python standard library. it does not call aws, read credentials, or grant tools to the model.

```bash
python3 -m ergo_lab models
python3 -m ergo_lab smoke
```

`models` checks the local kiro inventory for `amazon-ergo`. `smoke` sends one fixed prompt with `--trust-tools=` and prints the exit code, elapsed time, stdout, and stderr as json. a non-zero model command returns exit code 1; a local probe failure returns 2.

## evaluation

`evals/tasks.json` defines three ergo-only tracks:

1. the hosted fixture hello world on bedrock.
2. the open-weight smoke on `Amazon-FMR/Ergo` mxfp4.
3. the real-task controlled comparison of bedrock and the selected open-weight endpoint with identical context artifacts.

the fixture pipeline comes first. it proves corpus construction, retrieval, context hashes, prompt construction, output parsing, patch application, verification, result rows, and reports. fixture results are plumbing evidence, not model-quality evidence.

there are no non-ergo model arms. there is no coding-harness integration. other projects own the ec2 harness, lambda harness, and moodle extension. this repository does not change them.

## ember workshop fit

keep the december 17 workshop meta-only. ergo can help behind the scenes with lab-pack tests, trace validation, and code review. it must not judge the comparison images or become a new attendee prerequisite.

| workshop unit     | ergo role                                                                   |
| ----------------- | --------------------------------------------------------------------------- |
| cookbook mapping  | none; the meta cookbooks and shipped buddy evidence are the source of truth |
| comparison corpus | text-only trace and json checks; no image scoring                           |
| lab pack          | generate candidate tests, check stable ids, and review replay logic         |
| specs and art     | copy review only; no art generation or visual claims                        |
| listing           | code and test review                                                        |

## development

```bash
bin/check
bin/install-hooks
```

`bin/check` runs ruff formatting, ruff lint, pytest, shellcheck, and shfmt. `bin/install-hooks` installs the tracked pre-push hook into the repository common git directory. it never follows `core.hooksPath`, so a global hooks path is left alone. there is no hosted ci.

status and open gaps: [STATUS.md](STATUS.md).

## plans

- [amazon ergo roadmap](docs/agent-toolbox-roadmap.md): the ergo-only scope, hosted and open-weight serving paths, retrieval, runtime, compute profiles, and phase gates.
- [amazon ergo rag evaluation plan](docs/rag-eval-plan.md): the fixture hello world, open-weight smoke, controlled real-task matrix, data contracts, cost controls, and result schema.
- [cost and usage projections](docs/cost-and-usage-projections.md): bedrock developer usage, agent-loop examples, hosting and training scenarios, duration expectations, and teardown.
- [100-dollar ergo study](docs/ergo-experiment-plan.md): the planned bedrock developer-workflow study, free weight metadata, experiment designs, and budget controls.
- [ergo study protocol](docs/ergo-study-protocol.md): the run-once task qualification gate, paired cost comparison, artifact schemas, visualization pipeline, and blog/video capture plan.
- [ergo dispatch plan](docs/ergo-dispatch-plan.md): agent ownership, parallel qualification, live-run control, analysis shards, and review gates.
- [ergo blog plan](docs/ergo-blog-plan.md): the outline, voice rules, code-to-prose balance, and per-header visual todos. no images are created.
- [bedrock ergo fleet field notes](docs/bedrock-fleet-field-notes.md): measured bedrock behavior, costs, maxTokens floors, sharding rules, and the text plus vision fleet shape.

## footnote 1: amazon models on bedrock and their end-of-life dates

checked 2026-12-05 against the aws [models at a glance](https://docs.aws.amazon.com/bedrock/latest/userguide/model-cards.html) index, each model card, and the [model lifecycle (legacy)](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle-legacy.html) page. every model has one state: active, legacy (scheduled for retirement; for models launched before september 7, 2026, a model stays legacy at least 6 months before end-of-life), or end-of-life (removed, requests fail). "no sooner than" is a floor, not a schedule. on the checked date, no active amazon model had an announced end-of-life date.

**active**

| model                          | model id                                                   | does                                                       | launched   | end-of-life                                      |
| ------------------------------ | ---------------------------------------------------------- | ---------------------------------------------------------- | ---------- | ------------------------------------------------ |
| ergo-1.0                       | profiles `us.amazon.ergo-1.0` and `global.amazon.ergo-1.0` | text to text, agentic coding                               | 2026-12-01 | none announced; at least 45 days notice promised |
| nova pro                       | `amazon.nova-pro-v1:0`                                     | text, image, video to text; 300k context                   | 2024-12-05 | none announced; floor 2025-12-05 passed          |
| nova lite                      | see model card                                             | text, image, video to text; 300k context                   | 2024-12-05 | none announced; floor 2025-12-05 passed          |
| nova micro                     | `amazon.nova-micro-v1:0`                                   | text to text; 128k context                                 | 2024-12-05 | none announced; floor 2025-12-05 passed          |
| nova 2 lite                    | see model card                                             | text, image, video to text; 1m context; optional reasoning | 2025-12-02 | none announced; no sooner than 2026-12-02        |
| nova multimodal embeddings     | `amazon.nova-2-multimodal-embeddings-v1:0`                 | text, image, audio, video to vector                        | 2025-10-28 | none announced; no sooner than 2026-10-28        |
| nova 2 sonic                   | see model card                                             | speech to speech                                           | 2025-12-02 | none announced; no sooner than 2026-12-02        |
| nova 2.5 sonic                 | see model card                                             | speech to speech, tool calling                             | 2026-10-05 | none announced; no sooner than 2027-10-05        |
| titan text embeddings v2       | `amazon.titan-embed-text-v2:0`                             | text to vector; 8k context                                 | 2024-04-30 | none announced; floor 2025-04-30 passed          |
| titan embeddings g1 text       | `amazon.titan-embed-text-v1`                               | text to vector; 8k context                                 | 2023-09-28 | none announced; floor 2024-09-28 passed          |
| titan multimodal embeddings g1 | `amazon.titan-embed-image-v1`                              | text, image to vector                                      | 2023-11-29 | none announced; floor 2024-11-29 passed          |

the index also lists titan embeddings g1 - text v2 (`amazon.titan-embed-g1-text-02`, text to vector, 8k context). its card says active, end-of-life date n/a, and gives no launch date.

**reached end-of-life** (removed from the listed regions; requests fail)

| model       | model id                  | legacy from | end-of-life | regions                               |
| ----------- | ------------------------- | ----------- | ----------- | ------------------------------------- |
| nova sonic  | `amazon.nova-sonic-v1:0`  | 2026-03-13  | 2026-09-14  | ap-northeast-1, eu-north-1, us-east-1 |
| nova canvas | `amazon.nova-canvas-v1:0` | 2026-03-30  | 2026-09-30  | ap-northeast-1, eu-west-1, us-east-1  |
| nova reel   | `amazon.nova-reel-v1:0`   | 2026-03-30  | 2026-09-30  | ap-northeast-1, eu-west-1, us-east-1  |
| nova reel   | `amazon.nova-reel-v1:1`   | 2026-03-30  | 2026-09-30  | us-east-1                             |

lifecycle state differs by region. nova canvas and nova reel still have cards in the index, so they may remain active outside the listed regions. call `ListFoundationModels` in your region and read `modelLifecycle`.

**retiring soon:** no amazon model is in the legacy state with a scheduled date. models from other providers are, for example claude opus 4.1 on 2027-01-08, llama 4 maverick and scout on 2027-03-30, and claude sonnet 4.5 on 2027-04-08; see the legacy page for the full list.

**not confirmed either way.** nova premier (named as a tie-break judge in our [field notes](docs/bedrock-fleet-field-notes.md#first-party-judge-pick)), titan text express, titan text lite, titan text premier, and titan image generator do not appear in the current index or on the legacy page. we do not know if they were retired, renamed, or removed from the listing. treat nova premier in our notes as unavailable until a model card says otherwise.

## footnote 2: promotional credits and bedrock models

this is separate from aws activate credits. we found no official list of which bedrock models promotional credits cover. here is what the sources say.

- promotional credits offset eligible aws service fees under the [aws promotional credit terms](https://aws.amazon.com/awscredits/). [pioneer credits](https://aws.amazon.com/pioneer-credits/) say aws marketplace purchases are not eligible, and say credits work on amazon bedrock.
- some third-party bedrock models bill through aws marketplace, and promotional credits do not cover marketplace charges. forum reports describe the split (aws re:post threads on [bedrock credits](https://repost.aws/questions/QULMmXNMRwRvGSYm6OGt6e3Q/aws-credits-for-bedrock) and [claude opus 4.5 billed under marketplace](https://repost.aws/questions/QUrl2nATrQRWi1g2CV5ra5eA/claude-opus-4-5-is-being-billed-under-aws-marketplace)). we read only search snippets; our fetch could not open the threads, so treat them as unverified user reports. coverage can differ model by model.
- activate credits are an exception that aws spells out. the [activate terms](https://aws.amazon.com/activate/terms/) let them offset marketplace charges for third-party bedrock models ("bedrock 3p model spend").
- amazon first-party models (ergo, nova, titan) are sold by aws itself. ergo's model card says it runs under your existing aws agreement, not a marketplace agreement. our inference, not a statement from aws: promotional credits should cover first-party models. we have not tested it.

to check a given model, run one small call, then read the bills page in the billing console and see whether the line sits under amazon bedrock or aws marketplace. that is the only source we trust until aws publishes a list.
