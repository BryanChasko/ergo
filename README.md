# Getting to Know the Amazon Ergo Open-Weight Coding Model

a finished agent job on amazon ergo 1.0 costs 2 to 9 cents on amazon bedrock. the same model, handed an unsplit readme, burned 24 turns and wrote nothing, and self-hosting its public weights on eight h200 gpus costs about $45,600 if left running for 30 days. task size, output budget, and billing unit decide which of those outcomes a team gets. measured numbers on this page come from the bedrock and nova act run logs committed in [runs/](runs/README.md); estimates name their source in the text, and [references](docs/references/README.md) archives 42 published sources with what each adds.

![flair: path with three milestone dots](assets/flair/flair-start.svg)

## start with the hosting bill, then the agent loop

1. [five hosting paths and their bills](#billing-cents-per-token-credits-per-task-dollars-per-gpu-hour): token, credit, and gpu-hour pricing, including what each path charges while idle.
2. [one agent turn](#agent-jobs-small-tasks-finish-in-cents-unsplit-tasks-stall): the model asks for a tool, the harness runs it, and the test result decides whether the job is done.
3. [limits and workarounds](#limits-and-workarounds): context, output, image input, and service limits with the fix for each.

the files in [runs/](runs/README.md) are evidence for the measured figures, not the tutorial. start with [the run guide](runs/README.md) if you want to check a number.

![flair: router fan of nine dots over a grid](assets/flair/flair-model.svg)

## The model: 1.1 trillion parameters, 55 billion at work per token

_full size sets the memory bill; active size sets the per-token cost._

| fact             | value                                                                                              |
| ---------------- | -------------------------------------------------------------------------------------------------- |
| total parameters | 1.1 trillion                                                                                       |
| experts          | 256 routed, 8 chosen per token, plus 1 shared expert that always runs                              |
| active per token | about 55 billion                                                                                   |
| input context    | 1,048,576 tokens                                                                                   |
| maximum reply    | 128k tokens, reasoning included                                                                    |
| weights          | 626 gb (mxfp4), 1.17 tb (mxfp8), 2.22 tb (bf16)                                                    |
| input            | text only                                                                                          |
| layers           | 64: 48 attend to the last 512 tokens, 16 attend to the full context                                |
| speed on bedrock | over 400 output tokens per second (aws figure); turbo mode about 2,200, limited preview            |
| reasoning        | always on and billed as output tokens; `reasoning_effort` goes as low as `low` on chat completions |

the mixture-of-experts layout splits the cost in two. compute per token tracks the 55 billion active parameters, which keeps hosted calls cheap. memory tracks all 1.1 trillion, because every expert has to stay loaded, which is why self-hosting needs a multi-gpu node.

knowledge cutoff: may 2026 per the [aws bedrock model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html), june 2026 per the [hugging face model card](https://huggingface.co/Amazon-FMR/Ergo). license: the amazon ergo open-weights license, free for commercial use under amazon's acceptable use policy; a separate agreement applies only to model-as-a-service businesses above us$20 million in revenue over any 12 months ([aws product page](https://aws.amazon.com/products/ergo/)). on bedrock, ergo runs with zero data retention and zero operator access.

eight of 256 experts fire per token, with one shared expert always on; the full weights stay resident either way. no per-expert charge exists: the per-token price covers routing.

![one token through a router lighting 8 of 256 expert blocks plus 1 always-on shared block, the rest dark in memory](assets/charts/ergo-moe-1076x743.png)
_one token in · 8 of 256 lit · 1 shared always on_

### test-checked code work fits; unreviewed merges do not

strong fits are code work that a test can check: feature work, refactors, migrations, debugging, test generation, and review where the agent runs the check itself. the million-token context also suits whole-repository changes and long trace, log, and json analysis.

weak fits are merges without review (amazon says first-try accuracy trails the strongest closed models and recommends verifying output; palo alto networks measured credential leaks in 7.9% and installs of packages that do not exist in 9.5% of its security tests), simple high-volume calls where fixed reasoning adds cost and no value, and general-knowledge or scientific questions that need the strongest available model.

### pictures, short-text sorting, vectors, and browser steps go to other amazon models

pictures, cheap text sorting, and search vectors go to other amazon models on bedrock. browser steps go to nova act, a separate aws service.

| model                      | model id                                                                                    | what the model does                                                                                                     | typical role next to ergo                                                                                                                                                                                                                                                                                                                             |
| -------------------------- | ------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| nova pro                   | `us.amazon.nova-pro-v1:0`                                                                   | reads text, images, and video; writes text                                                                              | judges images. for rendered poses, a composite view with a strict pass or fail answer passed where a single view with a loose answer misjudged a known good pose                                                                                                                                                                                      |
| nova lite, nova 2 lite     | [models at a glance](https://docs.aws.amazon.com/bedrock/latest/userguide/model-cards.html) | same inputs as nova pro, cheaper and less capable                                                                       | pre-screens large image batches before a stronger judge; never gives the final pass                                                                                                                                                                                                                                                                   |
| nova micro                 | `us.amazon.nova-micro-v1:0`                                                                 | text in, text out; the fastest and cheapest nova                                                                        | sorts and labels short text. on 2026-12-09 one call labeled a readme-typo ticket as docs: 25 tokens in, 2 out, 1.4 seconds. an on-demand call to the plain model id `amazon.nova-micro-v1:0` is rejected because it names no inference profile; the same call through `us.amazon.nova-micro-v1:0` works                                               |
| titan text embeddings v2   | `amazon.titan-embed-text-v2:0`                                                              | turns text into a vector, a list of numbers where similar text gets similar numbers                                     | picks which files go into a prompt. on 2026-12-09 one sentence returned a 1024-number vector in 1.9 seconds                                                                                                                                                                                                                                           |
| nova multimodal embeddings | `amazon.nova-2-multimodal-embeddings-v1:0`                                                  | turns text, images, audio, or video into vectors                                                                        | search across mixed media. the [model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-amazon-nova-multimodal-embeddings.html) lists us-east-1 and us-gov-west-1, not us-west-2                                                                                                                                           |
| nova act                   | `nova-act-latest`, through the nova act service, not bedrock                                | drives a chromium browser from plain-language steps and returns structured results; built on a custom nova 2 lite model | checks a web ui that ergo built, since ergo cannot read screenshots. on 2026-12-10 it filled a local form and read the result back in 2 of 2 tasks, verified against the page, for about $0.05 ([run](runs/nova-act-20261210-r1/)). us-east-1 only, see the [user guide](https://docs.aws.amazon.com/nova-act/latest/userguide/what-is-nova-act.html) |

none of these models draws or edits pictures. every amazon model on bedrock is in the [reference tables](#reference-amazon-models-on-bedrock) at the end.

![flair: tool-call loop with jointed rig lines](assets/flair/flair-jobs.svg)

## Agent jobs: small tasks finish in cents, unsplit tasks stall

_in the logged runs, splitting the task and raising `maxTokens` turned stalls into finishes; tests decide what counts as done._

### each turn is one tool call and one tool result

a coding agent is a loop around the model. [`ergo_lab/agent.py`](ergo_lab/agent.py), the harness in this repo, gives each job its own git worktree (a second checkout of the target repo) and repeats three steps:

1. send the task, the conversation so far, and a tool list through the bedrock converse api (`aws bedrock-runtime converse`).
2. receive a tool call back: a tool name and its arguments, such as `read_file` with a path, or `run_tests`.
3. run that tool in the worktree and send its output back as the next message.

one round is a turn. a job ends when the model calls `finish`, or blocks at its turn limit. only the target repo's tests, checks, and gate count as a pass; the model's own summary of its work does not.

![agent loop: harness and model passing task plus tools, a tool call, and the tool output, with a turn counter beside](assets/charts/ergo-agent-loop-1076x743.png)
_task + tools · tool call · tool output · finish or cap_

### four settings decide whether a job finishes

**split big files.** an agent asked to audit a whole readme used 24 turns and wrote nothing. split into three 220-line pieces, the same audit finished in 5 turns per piece. this rests on one logged comparison.

![split vs whole on one readme audit: three numbered shards finishing in 5 turns each against the whole file looping 24 turns with nothing written](assets/charts/ergo-split-1076x496.png)
_3 shards at 5 turns each · whole file 24 turns · 0 words_

**leave enough output room.** `maxTokens` caps the tokens in one reply, and the hidden reasoning counts against the cap. set too low, the budget runs out mid-reasoning and no tool call or code arrives.

| job type            | `maxTokens`      | measured result                               |
| ------------------- | ---------------- | --------------------------------------------- |
| tool call           | 256              | 7 of 8 parallel workers returned no tool call |
| tool call           | 1024             | works; the floor for any tool call            |
| long code or report | 8,192 and 16,384 | cut off mid-task                              |
| long code or report | 32,768           | a retry finished in 6 turns                   |

**reuse the prompt prefix.** bedrock caches repeated input automatically, and cache reads cost $0.033 per million tokens on the us profile instead of $1.10. across all 633 logged bedrock calls, 82.2% of input tokens (9.95 million of 12.1 million) were cache reads, which cost about $0.33 instead of $10.95 uncached. keeping the system prompt, tool list, and staged files stable between turns keeps the prefix cacheable.

**name the files.** listing the exact files to read keeps turns off search. on a tiny one-file edit, naming files made no difference.

**let tests decide.** count a job as done only when the target repo's own tests or checks pass.

at 256 the hidden reasoning spends the whole reply budget, so the tool call never arrives and 7 of 8 parallel workers return nothing. at 1024 the same reasoning leaves room, so the tool call ships: 1024 is the floor for any tool use.

![two maxtokens caps to scale: 256 filled by reasoning with no tool call, 1024 with room to ship one, each with a measured example](assets/charts/ergo-maxtokens-budget-1076x743.png)
_256 chokes · 1024 clears · one measured example each_

### worked example: a sign animation job finished in 9 turns for $0.022

blender-asl-cheremes animates american sign language signs on 3d characters for a website (public mirror: [BryanChasko/blender-asl-cheremes-public](https://github.com/BryanChasko/blender-asl-cheremes-public)). each sign needs keyframe timing, a hand path that clears the body, and an exported animation clip. reference timing comes from a research dataset of recorded signs.

seventeen tools are available to the model on these jobs: file tools (`list_files`, `read_file`, `search_text`, `write_file`, `edit_file`), project tools (`set_layout`, `run_fit`, `apply_fit`, `run_tests`, `run_checks`, `run_gate`, `export_clip`, `verify_clip`, and three more), and `finish`.

a finished `goodbye` job, from [`runs/ergo-agent-20261204-r5/goodbye/`](runs/ergo-agent-20261204-r5/goodbye/):

| turn   | model called                                                      | harness returned                                                            |
| ------ | ----------------------------------------------------------------- | --------------------------------------------------------------------------- |
| 1      | `read_file .ergo/summary.json`                                    | reference timing for goodbye: a 16.4-frame movement at 24 frames per second |
| 2      | `set_layout` start 8, start hold 12, end 28, end hold 32, rest 44 | the layout, saved                                                           |
| 3 to 4 | `run_fit` on one character, then `apply_fit`                      | a hand path that clears the body, written as keyframes                      |
| 5      | `run_tests` and `run_gate`                                        | `171 passed`; the pose gate passed on all four characters                   |
| 6      | `run_checks`                                                      | the repo checks passed                                                      |
| 7 to 8 | `export_clip`, `verify_clip`                                      | `sign-goodbye.glb` exported and verified                                    |
| 9      | `finish`                                                          | job done                                                                    |

total: 9 turns, 10 tool calls, $0.022 in model fees.

![nine ledger rows, one per turn: the tool called and what it returned, from timing notes to a verified goodbye clip](assets/charts/ergo-goodbye-strip-1076x743.png)
_9 turns · 10 tool calls · $0.022 on bedrock_

### docs jobs, pipeline jobs, and extra context that cost more and helped nothing

- **docs.** audit and rewrite a repo readme, then write an agent guide for it, with writes limited to named files. 6 runs and 14 tasks logged $2.0389 in model calls.
- **pipeline.** parallel agents write scoring heuristics, a context builder, and a joint-range checking script, then generate candidate hand poses for one sign.
- **one small edit, with and without extra context.** six runs, 2 per setup, all passed the citation check. without extra context: 4 to 5 turns, $0.0076 to $0.0103 each. with extra context: 9 turns at about $0.02 each, then 6 to 7 turns at $0.0083 to $0.0095 after a prompt fix. at this size, extra context gave no gain.

### 7 of 13 jobs finished; blocked jobs cost more

of 13 agent jobs, from the 8 agent runs that wrote task reports, 7 finished at $0.0195 to $0.0925 each and 6 ended blocked at $0.038 to $0.1737 each, with nothing written. together they cost $0.9018 over 187 turns ([field notes](docs/bedrock-fleet-field-notes.md)). blocked jobs tended to cost more than finished ones. all logged bedrock calls, across 34 run folders, total $5.377 ([run logs](docs/run-logs.md)).

![chart of the 13 jobs: one bar per job in turns, finished and blocked in two colors, cost at each bar end](assets/charts/ergo-jobs-1076x743.png)
_7 finished · 6 blocked · $0.9018 over 187 turns_

![flair: five billing meters on a baseline](assets/flair/flair-billing.svg)

## Billing: cents per token, credits per task, dollars per gpu hour

_five setups with five billing units, all prices in us dollars; idle time is free on two and billed on the rest._

| setup                                | billing unit                   | when idle                             | numbers in this section                               |
| ------------------------------------ | ------------------------------ | ------------------------------------- | ----------------------------------------------------- |
| aws serverless: amazon bedrock       | per input and output token     | no charge                             | measured ([runs/](runs/README.md)) and aws price list |
| subscription: kiro cli               | kiro credits, plan then add-on | no charge beyond the plan fee         | kiro price list                                       |
| aws self-hosted: ec2 or sagemaker ai | per instance hour              | billed until deleted                  | aws price list and memory math                        |
| local self-hosted                    | owned hardware and power       | hardware already paid                 | memory math                                           |
| trainable: sagemaker hyperpod lora   | per cluster instance hour      | cluster instances bill while they run | sagemaker docs and price list                         |

a per-hour machine costs the same whether it serves one request or a thousand, so per-token and per-hour prices do not compare directly.

![five billing meters in a row: per token, per credit, per hour, owned hardware, per training hour, the idle-free two reading zero](assets/charts/ergo-five-meters-1076x743.png)
_five meters · two idle at $0 · every rate shown_

### aws serverless: amazon bedrock

**billing unit:** input and output tokens. **idle:** no charge.

| profile                  | where requests run             | input | output | cache read | cache write (30-minute ttl) |
| ------------------------ | ------------------------------ | ----- | ------ | ---------- | --------------------------- |
| `global.amazon.ergo-1.0` | any supported region worldwide | $1.00 | $3.00  | $0.03      | $1.25                       |
| `us.amazon.ergo-1.0`     | us regions only                | $1.10 | $3.30  | $0.033     | $1.375                      |

prices are per million tokens, from the [aws model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html). standard, flex, and batch tiers cost the same. published posts that quote "$1 and $3" are quoting the global profile. bedrock serves ergo through four apis: converse, invokemodel, responses, and openai-compatible chat completions.

measured, from [runs/](runs/README.md):

- one hello message: 68 tokens in, 67 out, 841 ms, about $0.0003.
- one tool call at `maxTokens` 1024: about $0.0025.
- a finished agent job: 2 to 9 cents.

estimated, from [cost and usage projections](docs/cost-and-usage-projections.md): one developer's month at 22 workdays, counted in model calls rather than typed prompts, since one coding task can make 10 to 50 calls. 20 small calls a day comes to about $5.32 a month on `us.amazon.ergo-1.0`; a stress test of 300 large calls a day, about $1,052.70.

### subscription: kiro cli

**billing unit:** kiro credits. **idle:** no charge beyond the monthly plan. **numbers:** kiro's price list; kiro publishes a credit multiplier for ergo, not a per-token price.

the kiro cli offers ergo as `amazon-ergo`.

- **availability.** the [kiro model table](https://kiro.dev/docs/models/) lists ergo as experimental and on paid plans only. individual subscribers use the us profile. on the eu profile, ergo is a preview for kiro enterprise organizations and uses global cross-region inference.
- **multiplier.** 1.2x the credits of kiro's auto model: a task that uses 10 credits on auto uses 12 on ergo.
- **plan credits.** pro is $20 a month for 1,000 credits, pro+ $40 for 2,000, pro max $100 for 5,000, and power $200 for 10,000, or $0.02 per included credit on every plan ([billing](https://kiro.dev/docs/billing/)). plan credits reset each month.
- **add-on credits.** after plan credits run out, paid plans can buy add-on credits at $0.04 each, twice the plan rate, in packs from $5 (125 credits) to $100. add-on credits last 12 months and are spent after plan credits ([add-on credits](https://kiro.dev/docs/billing/add-on-credits/)). with both used up, kiro pauses until the next purchase or the monthly reset.
- **worked example.** the 12-credit task in the multiplier example costs $0.24 from plan credits or $0.48 from add-on credits.

```bash
kiro-cli chat --list-models --format json
kiro-cli chat --v3 --model amazon-ergo
```

inside a session, `/model` switches models. a headless run with no tools:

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

**billing unit:** instance hours. **idle:** billed until the endpoint is deleted or the instance terminated. **numbers:** aws published on-demand prices and memory math, not measured runs.

precision decides the hardware. mxfp4 and mxfp8 store each parameter in 4 or 8 bits, in blocks that share a scale factor; bf16 uses 16 bits. fewer bits mean a smaller download and less gpu memory, at some cost to accuracy.

| precision | repository                                                              | download size |
| --------- | ----------------------------------------------------------------------- | ------------- |
| mxfp4     | [`Amazon-FMR/Ergo`](https://huggingface.co/Amazon-FMR/Ergo)             | 626 gb        |
| mxfp8     | [`Amazon-FMR/Ergo-mxfp8`](https://huggingface.co/Amazon-FMR/Ergo-mxfp8) | 1.17 tb       |
| bf16      | [`Amazon-FMR/Ergo-bf16`](https://huggingface.co/Amazon-FMR/Ergo-bf16)   | 2.22 tb       |

the full weights must fit in gpu memory with room left for the kv cache (working memory for the current context), activations, and the serving program. headroom is gpu memory minus weight size:

| precision       | 8-gpu h200 node, 1,128 gb (ec2 `p5e.48xlarge`) | 8-gpu b200 node, 1,432 gb (ec2 `p6-b200.48xlarge`) |
| --------------- | ---------------------------------------------- | -------------------------------------------------- |
| mxfp4, 626 gb   | fits, 502 gb headroom                          | fits, 806 gb headroom                              |
| mxfp8, 1,170 gb | does not fit, 42 gb short                      | fits, 262 gb headroom                              |
| bf16, 2,220 gb  | does not fit, 1,092 gb short                   | does not fit, 788 gb short                         |

bf16 needs a p6e-gb200 ultraserver or a multi-node layout. these fits are memory math, not tested serving setups, and the model card names no minimum gpu setup. serving programs documented on the card: `vllm serve "Amazon-FMR/Ergo"` and `python3 -m sglang.launch_server --model-path "Amazon-FMR/Ergo"`.

![three weight downloads against two rentable 8-gpu nodes, showing which fit and the headroom or shortfall on each](assets/charts/ergo-weight-trays-1076x743.png)
_626 fits both · 2220 fits neither · zero runs yet_

on-demand prices in us-west-2 for the mxfp4 node:

| machine                                            | per hour | 2-hour smoke test | minutes per $100 |
| -------------------------------------------------- | -------- | ----------------- | ---------------- |
| ec2 `p5e.48xlarge`                                 | $63.296  | $126.59           | about 94.8       |
| sagemaker ai `ml.p5en.48xlarge` (managed endpoint) | $72.795  | $145.59           | about 82.4       |

no self-hosted runs sit behind these numbers: they are aws list prices in us dollars, idle included, billed every hour the endpoint or instance exists.

![hourly aws bills: sagemaker $72.795 and ec2 $63.296 per hour, 2-hour smokes $145.59 and $126.59](assets/charts/rental-hourly.png)
_aws bills hourly · idle included · zero runs yet_

storage, data transfer, and bedrock token fees for comparison runs are extra. since an always-on endpoint bills every hour it exists, each test run deletes the endpoint and its configuration, or terminates the ec2 instance, before it ends. asynchronous inference can scale to zero between occasional runs and is the first option to check.

for a first smoke test, run the same tasks on sagemaker ai, then on ec2 if quota, container support, or memory fit blocks sagemaker, and record startup time, serving speed, and cost next to the bedrock numbers ([roadmap](docs/agent-toolbox-roadmap.md#cost-projections-and-teardown)).

### local self-hosted

**billing unit:** owned hardware and power. **idle:** power only. **numbers:** memory math.

at 141 gb per card (1,128 gb across one 8-card h200 node), the 626 gb mxfp4 weights need more than four cards before any headroom. a single workstation or personal machine cannot hold ergo.

### trainable: sagemaker hyperpod lora

**billing unit:** cluster instance hours. **idle:** cluster instances bill while they run ([sagemaker ai pricing](https://aws.amazon.com/sagemaker/ai/pricing/)). **numbers:** the published aws recipe and price, not a measured run.

aws publishes a lora recipe for fine-tuning ergo on sagemaker hyperpod. lora trains a small add-on layer instead of all 1.1 trillion parameters. the recipe uses 4 `ml.p6-b200.48xlarge` nodes (32 b200 gpus), bf16 base weights, 16,384-token training examples, and 2 passes over the data, at about $524.09 an hour. serverless customization does not list ergo.

![billing ladder: bedrock cents and kiro credits per use above, hourly gpu, owned hardware, and hyperpod training per hour below, all in us dollars](assets/charts/ergo-billing-ladder-1076x743.png)
_cents per use · us dollars per hour · every source labeled_

![flair: path detouring around a block](assets/flair/flair-limits.svg)

## Limits and workarounds

_every block rule in one place._

| limit                             | detail                                                                                                                                                                                                                                                                                                                                       | workaround                                                                     |
| --------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| no image input                    | bedrock rejects requests with an image block                                                                                                                                                                                                                                                                                                 | send pictures to nova pro                                                      |
| reasoning always on               | `reasoning_effort` (chat completions) accepts low to max; `none` returns http 400, and reasoning always bills as output                                                                                                                                                                                                                      | set `reasoning_effort` to low for simple calls, or send them to nova micro     |
| no temperature                    | converse rejects `temperature` on both profiles at 0.2 and 1.0 with a ValidationException; the same call without it succeeds ([run](runs/ergo-temperature-20261210-r1/), 2026-12-10)                                                                                                                                                         | leave it out of the request                                                    |
| inference profile required        | in-region inference is not offered, so on-demand calls must name `us.amazon.ergo-1.0` or `global.amazon.ergo-1.0`; the plain catalog id `amazon.ergo-1.0` is not called directly                                                                                                                                                             | use a profile id                                                               |
| no bedrock knowledge bases        | the managed retrieval feature does not support ergo                                                                                                                                                                                                                                                                                          | build retrieval in the application, for example with titan text embeddings v2  |
| no sagemaker serverless inference | 6 gb memory limit, no gpus                                                                                                                                                                                                                                                                                                                   | a gpu endpoint, ideally asynchronous so it can scale to zero                   |
| no bedrock custom model import    | fails all three [import limits](https://docs.aws.amazon.com/bedrock/latest/userguide/model-customization-import-model.html): weights under 200 gb (ergo's smallest are 626 gb), a supported architecture (mistral, mixtral, flan, llama, gptbigcode, qwen, gpt-oss; ergo is `ErgoForCausalLM`), and context under 128k (ergo's is 1,048,576) | a bedrock inference profile (us or global), or self-hosting                    |
| no small-budget fine-tune         | $100 covers about 11.4 minutes of the lora recipe ([trainable](#trainable-sagemaker-hyperpod-lora))                                                                                                                                                                                                                                          | improve prompts and retrieval first, then check the recipe and dataset locally |

custom model import would bill per custom model unit (cmu), a slice of serving capacity; bedrock sets the cmu count at import time from the model's architecture, size, and context length. in us-west-2, inference is $0.05718 per cmu per minute, metered in 5-minute windows from the first call and scaling to zero after 5 idle minutes, with a cold start of tens of seconds; storage is $1.95 per cmu per month; importing is free. aws sizes a llama 3.1 70b model with 128k context at 8 cmus: $0.457 a minute, about $27.45 an hour while active. prices: aws price list api (service `AmazonBedrock`, us-west-2, checked 2026-12-10) and the [bedrock pricing page](https://aws.amazon.com/bedrock/pricing/).

![flair: ledger ticks passing a gate](assets/flair/flair-contributors.svg)

## For contributors: measured numbers trace to committed logs

_how runs are recorded, checked, and compared._

### runs are logged, redacted, and rolled into a ledger

every run writes text logs under [runs/](runs/README.md), committed with the code. writers redact local paths and account ids, [`bin/check`](bin/check) blocks secrets, and `python3 -m ergo_lab.runlog ledger runs` rolls every call and task into [`runs/ledger/`](runs/ledger/). [run logs](docs/run-logs.md) covers the fields, the rules, and the loop for comparing one change at a time.

### bin/check gates every push

```bash
bin/check
bin/install-hooks
```

[`bin/check`](bin/check) runs ruff formatting, ruff lint, pytest, the run log check, shellcheck, and shfmt. [`bin/install-hooks`](bin/install-hooks) installs the tracked pre-push hook into this repository's git directory only and leaves any global hooks path alone. there is no hosted ci.

a standard-library probe checks that kiro lists ergo and sends one fixed prompt with no tools. the probe makes no aws call and reads no credentials.

```bash
python3 -m ergo_lab models
python3 -m ergo_lab smoke
```

`smoke` prints the exit code, elapsed time, stdout, and stderr as json. it returns 1 when the model command fails and 2 when the probe fails.

### three evaluation tracks share one fixture pipeline

[`evals/tasks.json`](evals/tasks.json) defines three tracks: a small fixture test on bedrock, the aws self-hosted smoke test on mxfp4 weights, and a task comparison of the two. the fixture test checks the pipeline end to end: retrieval, prompt building, patch application, verification, and result rows.

### the ember workshop uses ergo only behind the scenes

the december 17 ember workshop stays meta-only. behind the scenes, lab-pack tests, trace checks, and code review can use ergo. comparison image judging, art, and attendee prerequisites stay off it.

### deeper docs by topic

- [references](docs/references/README.md): 42 published sources on ergo and the models around it, summarized, with findings across them and open conflicts.
- [bedrock fleet field notes](docs/bedrock-fleet-field-notes.md): every measured bedrock number.
- [run logs](docs/run-logs.md): what each run records, the ledger, and the improvement loop.
- [cost and usage projections](docs/cost-and-usage-projections.md): monthly bedrock estimates, hosting and training scenarios, teardown.
- [agent toolbox roadmap](docs/agent-toolbox-roadmap.md): serving paths, retrieval, phases and gates.
- [rag evaluation plan](docs/rag-eval-plan.md): fixture test, self-hosted smoke, and comparison design.
- [100-dollar study](docs/ergo-experiment-plan.md) and [study protocol](docs/ergo-study-protocol.md): the planned bedrock study.
- [dispatch plan](docs/ergo-dispatch-plan.md) and [blog plan](docs/ergo-blog-plan.md): roles and the write-up outline.
- [STATUS.md](STATUS.md): dated results and open gaps.

![flair: model index grid with retired rows](assets/flair/flair-reference.svg)

## Reference: amazon models on bedrock

_every first-party model, checked 2026-12-05 against the aws [models at a glance](https://docs.aws.amazon.com/bedrock/latest/userguide/model-cards.html) index, each model card, and the [model lifecycle (legacy)](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle-legacy.html) page._

### active

| model                          | model id                                                                                    | does                                                             | launched   |
| ------------------------------ | ------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- | ---------- |
| ergo 1.0                       | profiles `us.amazon.ergo-1.0`, `global.amazon.ergo-1.0`                                     | text to text, agentic coding                                     | 2026-12-01 |
| nova pro                       | `amazon.nova-pro-v1:0`; us profile `us.amazon.nova-pro-v1:0`                                | text, image, video to text; 300k context                         | 2024-12-05 |
| nova lite                      | [models at a glance](https://docs.aws.amazon.com/bedrock/latest/userguide/model-cards.html) | text, image, video to text; 300k context                         | 2024-12-05 |
| nova micro                     | `amazon.nova-micro-v1:0`                                                                    | text to text; 128k context                                       | 2024-12-05 |
| nova 2 lite                    | [models at a glance](https://docs.aws.amazon.com/bedrock/latest/userguide/model-cards.html) | text, image, video to text; 1m context; optional reasoning       | 2025-12-02 |
| nova multimodal embeddings     | `amazon.nova-2-multimodal-embeddings-v1:0`                                                  | text, image, audio, video to vector; us-east-1 and us-gov-west-1 | 2025-10-28 |
| nova 2 sonic                   | [models at a glance](https://docs.aws.amazon.com/bedrock/latest/userguide/model-cards.html) | speech to speech                                                 | 2025-12-02 |
| nova 2.5 sonic                 | [models at a glance](https://docs.aws.amazon.com/bedrock/latest/userguide/model-cards.html) | speech to speech, with tool calling                              | 2026-10-05 |
| titan text embeddings v2       | `amazon.titan-embed-text-v2:0`                                                              | text to vector; 8k context                                       | 2024-04-30 |
| titan embeddings g1 - text     | `amazon.titan-embed-text-v1`                                                                | text to vector; 8k context                                       | 2023-09-28 |
| titan embeddings g1 - text v2  | `amazon.titan-embed-g1-text-02`                                                             | text to vector; 8k context                                       |            |
| titan multimodal embeddings g1 | `amazon.titan-embed-image-v1`                                                               | text and image to vector                                         | 2023-11-29 |

### outside bedrock

nova act is an aws service for browser agents, separate from bedrock, so it is missing from the bedrock model index. the python sdk installs with `pip install nova-act` (python 3.10 or later) and passes `nova-act-latest` as the model id. calls authenticate with an api key from [nova.amazon.com/act](https://nova.amazon.com/act) or with iam. the browser runs on your machine or in amazon bedrock agentcore browser, and each step goes to the managed service in us-east-1. sources: the [user guide](https://docs.aws.amazon.com/nova-act/latest/userguide/what-is-nova-act.html) and the [sdk readme](https://github.com/aws/nova-act). pricing is $4.75 per agent hour, billed per second, from the aws price list api (service `NovaAct`, us-east-1, effective 2025-12-01). amazon released a research preview on 2025-03-31 and general availability on 2025-12-02 ([what's new](https://aws.amazon.com/about-aws/whats-new/2025/12/build-automate-production-ui-workflows-nova-act/)). the run in [runs/nova-act-20261210-r1](runs/nova-act-20261210-r1/) drove a local form with iam auth: 2 of 2 tasks verified from the page text, 40.9 seconds of agent work, about $0.054, inside a 49.5-second workflow run. a local http page needs `skip_ssl_precheck=True`, because the sdk precheck rewrites http to https.

### retired

retired models are removed from the listed regions, and calls to them fail. ids come from the legacy page.

| model       | model id                  | retired    | regions                               |
| ----------- | ------------------------- | ---------- | ------------------------------------- |
| nova sonic  | `amazon.nova-sonic-v1:0`  | 2026-09-14 | ap-northeast-1, eu-north-1, us-east-1 |
| nova canvas | `amazon.nova-canvas-v1:0` | 2026-09-30 | ap-northeast-1, eu-west-1, us-east-1  |
| nova reel   | `amazon.nova-reel-v1:0`   | 2026-09-30 | ap-northeast-1, eu-west-1, us-east-1  |
| nova reel   | `amazon.nova-reel-v1:1`   | 2026-09-30 | us-east-1                             |

model state can differ by region. to check a region, call `ListFoundationModels` and read `modelLifecycle`.
