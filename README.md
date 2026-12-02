# ergo

field notes and reproducible evaluations for amazon ergo, with a focus on coding agents, the muse ember workshop, and the ec2 and lambda coding harnesses.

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

## hosted and self-hosted paths

amazon bedrock is the hosted path. the model card lists $1 per million input tokens, $0.03 per million cached input tokens, and $3 per million output tokens, with zero data retention. the bedrock model id and region list are not verified in this repo yet, so there is no bedrock client here.

the first open-weight milestone is a small local model on fixture tasks, not self-hosted ergo. it runs through the local runtime's openai-compatible endpoint with a pinned tag, digest, license, quantization, and context window. self-hosting ergo is a later rung that needs a residency, sustained-economics, or customization case.

the weights are available in three formats:

| precision | repository              | download size |
| --------- | ----------------------- | ------------- |
| mxfp4     | `Amazon-FMR/Ergo`       | 626 gb        |
| mxfp8     | `Amazon-FMR/Ergo-mxfp8` | 1.17 tb       |
| bf16      | `Amazon-FMR/Ergo-bf16`  | 2.22 tb       |

the model card documents vllm with `vllm serve "Amazon-FMR/Ergo"` and sglang with `python3 -m sglang.launch_server --model-path "Amazon-FMR/Ergo"`. neither path is tested here, and the card does not state a minimum gpu configuration.

## ember workshop fit

keep the december 17 workshop meta-only. ergo can help behind the scenes with lab-pack tests, trace validation, and code review. it must not judge the comparison images or become a new attendee prerequisite.

| workshop unit     | ergo role                                                                   |
| ----------------- | --------------------------------------------------------------------------- |
| cookbook mapping  | none; the meta cookbooks and shipped buddy evidence are the source of truth |
| comparison corpus | text-only trace and json checks; no image scoring                           |
| lab pack          | generate candidate tests, check stable ids, and review replay logic         |
| specs and art     | copy review only; no art generation or visual claims                        |
| listing           | code and test review                                                        |

a useful follow-up is a separate coding-only comparison on the python-to-rust transfer track. it does not belong in the 90-minute agenda.

## coding harness evaluation

`evals/tasks.json` defines five tracks:

1. the hello-world fixture track, which proves the pipeline with a pinned small open-weight model first and bedrock ergo second.
2. the ec2 harness's six coding tasks, with pass rate, wall time, tool calls, turns, and protected-file changes.
3. the lambda harness's three fixtures through an external driver that saves result text and applies a checker.
4. the deferred moodle maintenance-agent stress test, built from real project history and held-out tasks only after the fixture and bounded real-task gates pass.
5. offline ember trace tasks that use text only and keep `check_ledger.py` and `check_trace.py` as gates.

no harness code changes until the gates pass. the ec2 harness currently speaks the ollama protocol, and the lambda harness has no provider abstraction. the moodle extension stays read-only until its pilot gate passes. provider adapters and context hooks come only after the relevant advance gate. compare cost per accepted change, not token price alone.

## development

```bash
bin/check
bin/install-hooks
```

`bin/check` runs ruff formatting, ruff lint, pytest, shellcheck, and shfmt. `bin/install-hooks` installs the tracked pre-push hook into the repository common git directory. it never follows `core.hooksPath`, so a global hooks path is left alone. there is no hosted ci.

## status

see [STATUS.md](STATUS.md) for verified results and open gaps.

## plans

- [agent toolbox roadmap](docs/agent-toolbox-roadmap.md): fixture-first delivery, the open-weight adoption ladder, purpose-built agents, model routing, compute profiles, and runtime choices.
- [rag evaluation plan](docs/rag-eval-plan.md): the fixture hello world, controlled context and model matrix, data contracts, cost controls, and advance gate.
- [moodle maintenance-agent pilot](docs/moodle-agent-pilot.md): a deferred stress test with gold tasks, skills, verifiers, and a held-out gate after the general pipeline is proven.
