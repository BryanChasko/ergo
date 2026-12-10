# ergo

field notes and reproducible evaluations for amazon ergo: the hosted bedrock model and the open-weight release. the question this repo answers: call bedrock, or host the weights?

## short answer

call bedrock. measured fleet work cost cents per job. one hour of the cheapest self-hosting node costs $63.296, and bedrock custom model import cannot take the weights.

|              | bedrock                                                                                             | self-host                                                                                                                             |
| ------------ | --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| price        | $1.00 in / $3.00 out per 1m tokens (`global.amazon.ergo-1.0`); $1.10 / $3.30 (`us.amazon.ergo-1.0`) | ec2 `p5e.48xlarge` (8x h200, 1,128 gb) $63.296/hr; sagemaker `ml.p5en.48xlarge` $72.795/hr (us-west-2 on-demand)                      |
| 2-hour smoke | metered tokens only                                                                                 | about $126.59 ec2, $145.59 sagemaker, plus storage, transfer, and bedrock token charges                                               |
| fine-tune    | none run here; aws documents sagemaker only                                                         | sft lora on 4 `ml.p6-b200.48xlarge` nodes (32 b200), bf16, 16,384 sequence, 2 epochs: about $524.09/hr, so $100 buys about 11 minutes |
| status       | measured in this repo                                                                               | not tested here; vllm and sglang commands are from the model card                                                                     |

arithmetic, not a measurement: one ec2 hour at $63.296 equals about 21m output tokens at the global bedrock rate.

## the model

open-weights, text-only mixture-of-experts model for software engineering and agentic work, released by amazon frontier model research on december 1, 2026.

| fact                 | value                                            |
| -------------------- | ------------------------------------------------ |
| parameters           | 1.1t total, 55b active per token                 |
| experts              | 256 routed, 8 active, plus 1 shared              |
| context / max output | 1,048,576 / 128k tokens                          |
| reasoning            | fixed, always on; thinking tokens bill as output |
| input                | text only; an image block is rejected            |
| knowledge cutoff     | june 2026                                        |

sources: [model card](https://huggingface.co/Amazon-FMR/Ergo), [aws product page](https://aws.amazon.com/products/ergo/), [kiro model table](https://kiro.dev/docs/models/).

## what bedrock cost and where it stalled

13 fleet coding jobs: 187 turns, $0.9018. 7 finished at $0.0195 to $0.0925 each. 6 ended blocked and delivered nothing, at $0.038 to $0.1737 each. a stalled job costs more and delivers nothing.

- an unsharded whole-file audit wrote nothing in 24 turns. the same work split into three 220-line shards finished in 5 turns each.
- `maxTokens` 256 failed 7 of 8 parallel tool-call workers (output capped, no tool call). 1024 is the floor for tool calls. long code needs 16,384 or more; truncation appeared at 8,192 and at 16,384, and a retry that doubled to 32,768 finished in 6 turns.
- images go to a separate vision model (`us.amazon.nova-pro-v1:0` is the default judge). ergo does not judge pixels.
- the temperature field is rejected. omit it.
- the base model id is not directly callable; use an inference profile. bedrock lists knowledge bases as unsupported, so retrieval stays in this repository.

full tables, run folders, and the fleet rules: [bedrock ergo fleet field notes](docs/bedrock-fleet-field-notes.md).

## what self-hosting needs

| precision | repository              | download |
| --------- | ----------------------- | -------- |
| mxfp4     | `Amazon-FMR/Ergo`       | 626 gb   |
| mxfp8     | `Amazon-FMR/Ergo-mxfp8` | 1.17 tb  |
| bf16      | `Amazon-FMR/Ergo-bf16`  | 2.22 tb  |

| use           | ec2 candidate                                |
| ------------- | -------------------------------------------- |
| mxfp4 serving | `p5e.48xlarge`, 8x h200, 1,128 gb            |
| mxfp8         | `p6-b200.48xlarge`, 8x blackwell, 1,432 gb   |
| bf16          | p6e-gb200 ultraserver or a multi-node layout |

the model card documents `vllm serve "Amazon-FMR/Ergo"` and `python3 -m sglang.launch_server --model-path "Amazon-FMR/Ergo"`. neither is tested here, and the card gives no minimum gpu configuration. the candidates above are weight-fit guesses, not validated recipes. the local computer is a control plane, not an ergo host.

- bedrock custom model import is ruled out: 200 gb text limit against 626 gb of mxfp4 weights.
- bedrock marketplace does not list ergo.
- first candidate: a sagemaker ai real-time endpoint (large model inference container, vllm). container support for ergo is unverified. fallback: a bounded ec2 node with vllm or sglang if quota, container support, or instance fit blocks the managed path. self-hosting is one option, not the goal: run the same fixtures and record startup, serving metrics, and cost.
- a real-time endpoint bills while `InService`, idle or not. delete the endpoint and endpoint configuration, or terminate the instance, in the same run. for recurring sporadic runs, preflight asynchronous inference with scale-to-zero. serverless inference is out: 6 gb memory limit, no gpu.
- customization: prompt optimization and retrieval first, then local recipe and dataset validation. serverless customization is unverified because the sequence-length table omits ergo. the [100-dollar study](docs/ergo-experiment-plan.md) keeps gpu training out of scope.

cost tables and the teardown contract: [roadmap](docs/agent-toolbox-roadmap.md#cost-projections-and-teardown).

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
