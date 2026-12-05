# ergo

field notes and reproducible evaluations for amazon ergo: the hosted bedrock model, the open-weight release, application-orchestrated retrieval, and open-weight hosting.

## what it is

amazon ergo is an open-weights, text-only mixture-of-experts model for software engineering and agentic workflows. amazon frontier model research released it on december 1, 2026.

| fact             | value                                                                                 |
| ---------------- | ------------------------------------------------------------------------------------- |
| parameters       | 1.1t total, 55b active per token                                                      |
| architecture     | 256 routed experts, 8 active, plus 1 shared expert                                    |
| context          | 1,048,576 tokens                                                                      |
| maximum output   | 128k tokens                                                                           |
| reasoning        | fixed; ergo always reasons                                                            |
| input            | text only; no images, screenshots, or diagrams                                        |
| license          | amazon ergo open-weights license, commercial use subject to the acceptable use policy |
| knowledge cutoff | june 2026                                                                             |

sources: [model card](https://huggingface.co/Amazon-FMR/Ergo), [aws product page](https://aws.amazon.com/products/ergo/), [kiro model table](https://kiro.dev/docs/models/).

## use it for

- feature work, refactors, and code migrations that have tests.
- debugging, test generation, and review where the agent can run the check.
- repository-scale reading and changes that benefit from the 1m-token context.
- trace, log, and json analysis where the input is text.
- building and checking workshop tooling, fixtures, and replay paths.

amazon reports 74.2% on deepswe, 31.5% on frontierswe v2, and 46.2% on terminal-bench 4.0. treat these as vendor-reported results until the local evaluation in `evals/tasks.json` produces its own rows.

## do not use it for

- judging photos, screenshots, or diagrams. this release cannot read them.
- unreviewed merges. amazon says first-attempt accuracy trails the strongest closed models and recommends self-verification.
- simple, high-volume calls where fixed reasoning adds output tokens without adding value.
- general-knowledge or scientific-reasoning work that needs the strongest available model.
- claims about the ember workshop. the workshop evidence and cookbooks stay meta-only.

## quickstart in kiro cli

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

## hosted and open-weight paths

amazon bedrock is the first serving path. use `us.amazon.ergo-1.0` or `global.amazon.ergo-1.0`; the base model id is not directly callable. the bedrock model card lists knowledge bases as unsupported, so retrieval stays in this repository.

open weights are the first milestone after the hosted fixture hello world. self-hosting is one option, not the goal. preflight a sagemaker ai real-time endpoint with the large model inference container and vllm first. fall back to a bounded ec2 node with vllm or sglang if quota, container support, or instance fit blocks the managed path. run the same fixtures, record startup, serving metrics, and cost, and delete the endpoint and endpoint configuration or terminate the instance in the same run.

a sagemaker real-time endpoint bills while `InService`, even when idle. no endpoint is left running between evaluation runs. for recurring sporadic runs, preflight asynchronous inference with scale-to-zero. serverless inference is not a candidate: it has a 6 gb memory limit and no gpu support.

planning rates for us-west-2 on-demand: a 2-hour smoke is about $145.59 on sagemaker `ml.p5en.48xlarge` or $126.59 on ec2 `p5e.48xlarge`, plus storage, data transfer, and bedrock token charges. training is a separate job: the official sft lora recipe uses 4 `ml.p6-b200.48xlarge` nodes at about $524.09 per hour, so a 100-dollar budget is not a useful training run. the sagemaker p5en rate is $72.795 per node-hour for sensitivity scenarios. see the [roadmap cost tables](docs/agent-toolbox-roadmap.md#cost-projections-and-teardown) for hosting, training, and the delete-and-verify teardown contract.

| hosting option                  | current fit                                                                                        |
| ------------------------------- | -------------------------------------------------------------------------------------------------- |
| bedrock custom model import     | ruled out for the current artifact: 200 gb text limit, mxfp4 is 626 gb                             |
| bedrock marketplace             | ergo is not in the current compatibility table                                                     |
| sagemaker ai real-time endpoint | first candidate; `ml.p5en.48xlarge` at $72.795/hr, lmi and vllm, ergo container support unverified |
| ec2 with vllm or sglang         | fallback; `p5e.48xlarge` at $63.296/hr, sizing unverified                                          |

the weights are available in three formats:

| precision | repository              | download size |
| --------- | ----------------------- | ------------- |
| mxfp4     | `Amazon-FMR/Ergo`       | 626 gb        |
| mxfp8     | `Amazon-FMR/Ergo-mxfp8` | 1.17 tb       |
| bf16      | `Amazon-FMR/Ergo-bf16`  | 2.22 tb       |

the model card documents vllm with `vllm serve "Amazon-FMR/Ergo"` and sglang with `python3 -m sglang.launch_server --model-path "Amazon-FMR/Ergo"`. neither path is tested here, and the card does not state a minimum gpu configuration.

| use                 | ec2 candidate                                          |
| ------------------- | ------------------------------------------------------ |
| mxfp4 serving smoke | `p5e.48xlarge`, 8x h200, 1,128 gb                      |
| mxfp8               | `p6-b200.48xlarge`, 8x blackwell, 1,432 gb             |
| bf16                | p6e-gb200 ultraserver or a supported multi-node layout |

these are weight-fit candidates, not validated ergo recipes. the local computer is a control plane and is not an ergo host.

## customization

aws confirms that ergo can be customized on sagemaker ai and ships an official sft lora recipe. the recipe uses 4 `ml.p6-b200.48xlarge` nodes, 32 b200 gpus, bf16 base weights, a 16,384-token sequence, and 2 epochs. at about $524.09 per hour, a 100-dollar budget is not a useful training run.

the serverless sequence-length table does not list ergo, so token-priced serverless customization is unverified. the practical path is prompt optimization and retrieval first, then local recipe and dataset validation. the [100-dollar study](docs/ergo-experiment-plan.md) keeps gpu training out of scope.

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

## status

see [STATUS.md](STATUS.md) for verified results and open gaps.

## plans

- [amazon ergo roadmap](docs/agent-toolbox-roadmap.md): the ergo-only scope, hosted and open-weight serving paths, retrieval, runtime, compute profiles, and phase gates.
- [amazon ergo rag evaluation plan](docs/rag-eval-plan.md): the fixture hello world, open-weight smoke, controlled real-task matrix, data contracts, cost controls, and result schema.
- [cost and usage projections](docs/cost-and-usage-projections.md): bedrock developer usage, agent-loop examples, hosting and training scenarios, duration expectations, and teardown.
- [100-dollar ergo study](docs/ergo-experiment-plan.md): the planned bedrock developer-workflow study, free weight metadata, experiment designs, and budget controls.
- [ergo study protocol](docs/ergo-study-protocol.md): the run-once task qualification gate, paired cost comparison, artifact schemas, visualization pipeline, and blog/video capture plan.
- [ergo dispatch plan](docs/ergo-dispatch-plan.md): agent ownership, parallel qualification, live-run control, analysis shards, and review gates.
- [ergo blog plan](docs/ergo-blog-plan.md): the outline, voice rules, code-to-prose balance, and per-header visual todos. no images are created.
- [bedrock ergo fleet field notes](docs/bedrock-fleet-field-notes.md): measured bedrock behavior, costs, maxTokens floors, sharding rules, and the text plus vision fleet shape.
