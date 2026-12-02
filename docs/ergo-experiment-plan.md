# 100-dollar ergo study

status: proposed
date: 2026-12-02
owner: ergo-lab

## purpose

use a 100-dollar ceiling to learn how amazon ergo behaves in developer workflows and what it costs to put it through its paces. the study uses bedrock on-demand and offline analysis. it does not rent gpu capacity, download the 626 gb weights, or train a model.

no live calls have been made. execution requires preflight, an explicit `--execute` flag, and a per-run budget cap.

## rules

- use `us.amazon.ergo-1.0` for the primary study. record the profile and region.
- use the same fixture tasks and context hashes across arms.
- run offline checks first. `bin/check` makes no live calls.
- start with 10 representative tasks, measure, then scale.
- stop on credential or access failures. do not switch models.
- mark blocked rows instead of dropping them.
- report every failed and blocked row.
- keep the open-weight hosting and training plans separate from this bedrock study.

## free weight metadata

the small configuration files are public even though the weights are 626 gb. they provide useful evidence without a weight download.

| field                      | value                                              | why it matters                                                                                    |
| -------------------------- | -------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| architecture               | `ErgoForCausalLM`                                  | this is a distinct architecture, not a drop-in small-model recipe                                 |
| model flavor               | `55b`                                              | the config names the active-parameter class                                                       |
| layers and hidden size     | 64 layers, 8192 hidden size                        | depth and width drive activation and serving memory                                               |
| attention                  | 64 heads, 8 key-value heads, head dimension 128    | attention shape affects kv-cache and long-context cost                                            |
| local and global attention | 512-token local window, global every 4 layers      | long-context tests should place evidence at different positions                                   |
| experts                    | 256 experts, 8 active per token                    | compute per token is lower than a dense 1.1t model, but all experts need memory and communication |
| routing                    | sigmoid top-k, deepseek load-balance strategy      | routing is part of the model behavior, not a serving option                                       |
| positions and vocabulary   | 1,048,576 positions, 262,144 vocabulary            | long context is architectural, but it is not free                                                 |
| quantization               | mxfp4, bfloat16 torch dtype in the config          | the artifact is an inference format, not a training recipe                                        |
| generation                 | temperature 1.0, top_p 0.99, max_new_tokens 131072 | the driver still sets an explicit output cap for quota and cost                                   |

sources: [config.json](https://huggingface.co/Amazon-FMR/Ergo/raw/main/config.json) and [generation_config.json](https://huggingface.co/Amazon-FMR/Ergo/raw/main/generation_config.json), checked on 2026-12-02.

## experiments

estimates use `us.amazon.ergo-1.0` at $1.10 per million input tokens and $3.30 per million output tokens. they are planning estimates, not measured usage.

| experiment                  | design                                                                  | calls | input tokens | output tokens | estimated cost |
| --------------------------- | ----------------------------------------------------------------------- | ----: | -----------: | ------------: | -------------: |
| developer workflow baseline | 20 tasks x 20 calls x 2 repetitions at 10k input and 1k output per call |   800 |        8.00m |         0.80m |         $11.44 |
| context and retrieval value | 30 tasks x 4 arms x 3 repetitions at 20k input and 3k output per call   |   360 |        7.20m |         1.08m |         $11.48 |
| long-context practicality   | 4 calls each at 100k, 250k, 500k, and 1m input, 8k output               |    16 |        7.40m |         0.13m |          $8.56 |
| reasoning and repair        | 20 tasks x 3 attempts at 30k input and 5k output per call               |    60 |        1.80m |         0.30m |          $2.97 |
| held-out confirmation       | 20 tasks x 2 arms x 3 repetitions at 20k input and 3k output per call   |   120 |        2.40m |         0.36m |          $3.83 |
| team policy simulation      | offline replay of measured traces                                       |     0 |            0 |             0 |          $0.00 |
| total                       |                                                                         | 1,356 |       26.80m |         2.67m |         $38.28 |

### 1. developer workflow baseline

question: what does one developer task cost when the agent reads, edits, tests, and retries?

- run 20 representative tasks through the agent loop.
- record calls per task, input and output tokens per call, latency, retries, verifier result, and cost per passed task.
- repeat once to estimate variance.

output: measured usage distributions that replace the light, active, and heavy assumptions in [cost-and-usage-projections.md](cost-and-usage-projections.md).

### 2. context and retrieval value

question: does targeted context improve pass rate enough to justify its tokens?

- compare `none`, `lexical`, `vector`, and length-matched `random` arms.
- use three repetitions per task and arm.
- score pass rate, retrieval recall, context tokens, latency, and cost per passed task.
- if the pinned embedding model is absent, mark vector rows blocked and continue with the other arms.

output: a context policy for developer teams and a measured retrieval-lift estimate.

### 3. long-context practicality

question: what does the 1,048,576-position context cost and how does evidence position change results?

- test 100k, 250k, 500k, and 1m input tokens.
- place the needed evidence at the beginning, middle, and end of the context.
- record latency, output tokens, truncation, verifier result, and cost.

output: a practical context guide that separates the advertised maximum from useful day-to-day context sizes.

### 4. reasoning and repair

question: when does a retry help, and when does it only add cost?

- allow an initial attempt and two repair attempts on 20 tasks.
- feed verifier output back without changing protected tests.
- classify failures as missing context, unclear instructions, tool defect, reasoning gap, or capacity.

output: a retry policy and a failure taxonomy for the team playbook.

### 5. held-out confirmation

question: do the selected context and retry policies generalize?

- tune only on development tasks.
- run the selected policy once on held-out tasks with three repetitions.
- compare against the no-context baseline on the same tasks.

output: a held-out result that separates a real improvement from prompt tuning on the development set.

### 6. team policy simulation

question: which defaults should a developer team adopt?

- replay the measured traces offline.
- compare context caps, retry caps, and per-task budget caps.
- estimate monthly cost for light, active, heavy, and stress usage from measured calls and tokens.

output: recommended defaults, budget guardrails, and escalation rules.

## budget controls

| item                                   |  amount |
| -------------------------------------- | ------: |
| planned experiments                    |  $38.28 |
| replication and failure reruns, capped |  $30.00 |
| unallocated contingency                |  $31.72 |
| hard ceiling                           | $100.00 |

the planned experiments do not need to spend the full budget. the reserve covers reruns and additional held-out tasks. a run stops before a call that would exceed its configured cap.

## deliverables

- measured calls per task, tokens per call, latency, and cost per passed task.
- retrieval lift and context-token overhead.
- a practical long-context guide.
- a failure taxonomy and retry policy.
- a developer-team playbook with budget defaults and escalation rules.
- an open-weight hosting decision record that compares sagemaker, ec2, custom model import, and marketplace without running them.
- updates to [cost-and-usage-projections.md](cost-and-usage-projections.md) that separate measured values from assumptions.

## acceptance

- every result row records run id, task id, model id, context hash, input tokens, output tokens, latency, cost, and verifier output.
- every planned row is present or explicitly blocked.
- no protected file changes and no unresolved driver errors.
- `bin/check` remains offline and exits 0.
- the final report reconciles token and cost totals with the rows.
- the report states what was not measured and what remains unverified.

## not in scope

- gpu hosting, weight downloads, training, or fine-tuning.
- non-ergo models.
- coding-harness integration.
- production deployments.
- claims from a single run or a small task set beyond the measured evidence.
