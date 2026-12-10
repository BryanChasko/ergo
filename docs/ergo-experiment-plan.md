# 100-dollar ergo study

story told in [readme](../README.md). numbers and plans in this file feed the readme sections.

status: proposed
date: 2026-12-02
owner: ergo-lab

## purpose

use a 100-dollar ceiling to learn how amazon ergo behaves in developer workflows and what it costs to put it through its paces. the study uses bedrock on-demand and offline analysis. it does not rent gpu capacity, download the 626 gb weights, or train a model.

no live calls have been made. execution requires preflight, an explicit `--execute` flag, and a per-run budget cap.

the run-once protocol, task sources, artifact schemas, and visualization pipeline are in [ergo-study-protocol.md](ergo-study-protocol.md). the dispatch and blog workflow is in [ergo-dispatch-plan.md](ergo-dispatch-plan.md) and [ergo-blog-plan.md](ergo-blog-plan.md).

## rules

- use `us.amazon.ergo-1.0` for the primary study. record the profile and region.
- use the same fixture tasks and context hashes across arms.
- run offline checks first. `bin/check` makes no live calls.
- complete the task qualification gate in [ergo-study-protocol.md](ergo-study-protocol.md) before any paid call.
- start with 10 representative tasks, measure, then scale.
- stop on credential or access failures. keep the pinned model `us.amazon.ergo-1.0` for the run.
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

## customization and retrieval ladder

aws's optimizer guidance starts with the cheapest fix: prompt optimization, retrieval, supervised fine-tuning, then preference and reinforcement learning. this repository follows the same order. retrieval and prompt work need no training run.

| rung                                 | what it changes                | evidence in this repo                                        | under the $100 ceiling                            |
| ------------------------------------ | ------------------------------ | ------------------------------------------------------------ | ------------------------------------------------- |
| prompt optimization                  | instructions and examples      | bedrock prompt optimization or a measured prompt revision    | yes, through the bedrock experiments              |
| retrieval                            | context supplied at inference  | lexical, vector, and random-control arms                     | yes, through the context experiment               |
| recipe dry run                       | dataset and configuration only | official recipe inspection and local schema/token validation | yes, no gpu calls                                 |
| sft lora                             | adapter weights                | official sagemaker hyperpod recipe                           | no, the confirmed topology costs about $524.09/hr |
| preference or reinforcement learning | reward and policy behavior     | no ergo recipe verified in this repository                   | no, not funded and not verified                   |

### official sft lora recipe

aws links an official recipe from the [sagemaker model customization page](https://aws.amazon.com/sagemaker/ai/model-customization/). the recipe is a starting point, not evidence of serverless support.

| field        | value                                                                           |
| ------------ | ------------------------------------------------------------------------------- |
| recipe       | `verl-sft-ergo-1-dot-0-p6-b200-48xl-16k-tt-lora`                                |
| technique    | supervised fine-tuning with lora, rank 32, alpha 64                             |
| base weights | `Amazon-FMR/Ergo-bf16`                                                          |
| topology     | 4 nodes, 8 gpus per node, 32 b200 gpus total                                    |
| instance     | `ml.p6-b200.48xlarge`                                                           |
| engine       | fsdp2, bf16, gradient checkpointing                                             |
| sequence     | 16,384 tokens, errors on longer rows                                            |
| data         | `messages` and `tools` keys, final-assistant supervision, legacy-v1 tool schema |
| schedule     | 2 epochs, batch 32, micro-batch 1 per gpu                                       |
| output       | lora adapter, merged on final save                                              |

sources: [recipe](https://github.com/aws/sagemaker-hyperpod-recipes/blob/main/hyperpod_recipes/recipes_src/fine-tuning/ergo-0_9_0/verl-sft-ergo-1-dot-0-p6-b200-48xl-16k-tt-lora.yaml), [resolved recipe](https://raw.githubusercontent.com/aws/sagemaker-hyperpod-recipes/main/recipes_collection/recipes/fine-tuning/ergo-0_9_0/verl-sft-ergo-1-dot-0-p6-b200-48xl-16k-tt-lora.yaml), [model config](https://raw.githubusercontent.com/aws/sagemaker-hyperpod-recipes/main/hyperpod_recipes/recipes_src/fine-tuning/hydra_config/verl-0_9_0/model_config/ergo-1-dot-0.yaml), and [launcher](https://raw.githubusercontent.com/aws/sagemaker-hyperpod-recipes/main/launcher_scripts/ergo-0_9_0/run_verl_sft_ergo_1_dot_0_p6_b200_48xl_16k_tt_lora.sh).

the [serverless sequence-length table](https://docs.aws.amazon.com/sagemaker/latest/dg/customizing-models-sequence-lengths.html) does not list ergo. serverless customization is therefore unverified for ergo, even though the product page advertises sagemaker customization. require console or api confirmation before planning token-priced serverless training.

### customization budget math

the official topology costs `4 * $131.02272 = $524.09` per hour at the us-west-2 training rate. a 100-dollar budget buys about 11.4 minutes, before storage and data transfer. that is not a useful fine-tune and may not cover startup and one complete step.

| topology                  | usd/hour | 30 minutes | 1 hour |  4 hours |  24 hours |
| ------------------------- | -------: | ---------: | -----: | -------: | --------: |
| 4 x `ml.p6-b200.48xlarge` |   524.09 |     262.05 | 524.09 | 2,096.36 | 12,578.18 |

a tiny mechanics-only job is not funded. revisit only if a supported cheaper path is confirmed or the budget changes.

## experiments

estimates use `us.amazon.ergo-1.0` at $1.10 per million input tokens and $3.30 per million output tokens. they are planning estimates, not measured usage. paired-row call estimates use the 20-call cap, so those costs are upper bounds.

| experiment                           | design                                                      | calls | input tokens | output tokens | estimated cost |
| ------------------------------------ | ----------------------------------------------------------- | ----: | -----------: | ------------: | -------------: |
| development paired comparison        | 6 tasks x 2 arms x 3 repetitions x 20 calls                 |   720 |        7.20m |         0.72m |         $10.30 |
| context and retrieval ablation       | 6 tasks x 5 arms x 3 repetitions at 20k input and 3k output |    90 |        1.80m |         0.27m |          $2.87 |
| long-context practicality            | 4 calls each at 100k, 250k, 500k, and 1m input, 8k output   |    16 |        7.40m |        0.128m |          $8.56 |
| reasoning and repair                 | 6 tasks x 3 attempts at 30k input and 5k output             |    18 |        0.54m |         0.09m |          $0.89 |
| held-out confirmation                | 6 tasks x 2 arms x 3 repetitions x 20 calls                 |   720 |        7.20m |         0.72m |         $10.30 |
| policy simulation and recipe dry run | offline                                                     |     0 |            0 |             0 |          $0.00 |
| total                                |                                                             | 1,564 |       24.14m |        1.928m |         $32.92 |

### 1. development paired comparison

question: what does one developer task cost out of the box versus tailored?

- run 6 development tasks through both arms, three repetitions per arm.
- record calls per task, input and output tokens per call, latency, retries, verifier result, and cost per passed task.
- compare paired per-task outcomes. tune only on development tasks.

output: measured usage distributions and the first out-of-box versus tailored comparison.

### 2. context and retrieval value

question: does targeted context improve pass rate enough to justify its tokens?

- compare `baseline`, `prompt-optimized`, `lexical`, `vector`, and length-matched `random` arms on 6 development tasks.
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

- allow an initial attempt and two repair attempts on 6 development tasks.
- feed verifier output back without changing protected tests.
- classify failures as missing context, unclear instructions, tool defect, reasoning gap, or capacity.

output: a retry policy and a failure taxonomy for the team playbook.

### 5. held-out confirmation

question: do the selected context and retry policies generalize?

- tune only on development tasks.
- run the selected policy once on 6 held-out tasks with three repetitions.
- compare against the no-context baseline on the same tasks.

output: a held-out result that separates a held-out improvement from prompt tuning on the development set.

### 6. team policy simulation

question: which defaults should a developer team adopt?

- replay the measured traces offline.
- compare context caps, retry caps, and per-task budget caps.
- estimate monthly cost for light, active, heavy, and stress usage from measured calls and tokens.

output: recommended defaults, budget guardrails, and escalation rules.

### 7. recipe and dataset dry run

question: is a future lora run worth its topology cost?

- inspect the official recipe and validate the `messages` and `tools` schema locally.
- count dataset tokens and estimate steps from the recipe's batch and epoch settings.
- record the 4-node cost estimate and a go/no-go recommendation. no gpu calls.

output: a recipe and dataset decision record with a measured data profile and a clear budget gate.

## budget controls

| item                                   |  amount |
| -------------------------------------- | ------: |
| planned experiments                    |  $32.92 |
| replication and failure reruns, capped |  $30.00 |
| unallocated contingency                |  $37.08 |
| ceiling                                | $100.00 |

the planned experiments cost only part of the full budget. the reserve covers reruns and additional held-out tasks. a run stops before a call that would exceed its configured cap.

## deliverables

- measured calls per task, tokens per call, latency, and cost per passed task.
- out-of-box versus tailored cost per passed task and human review time.
- retrieval lift and context-token overhead.
- a practical long-context guide.
- a failure taxonomy and retry policy.
- a developer-team playbook with budget defaults and escalation rules.
- generated charts, heuristic cards, samples, and blog/video storyboards tied to result rows.
- an open-weight hosting decision record that compares sagemaker, ec2, custom model import, and marketplace without running them.
- a recipe and dataset decision record with schema validation, token counts, and a go/no-go estimate for the official lora path.
- updates to [cost-and-usage-projections.md](cost-and-usage-projections.md) that separate measured values from assumptions.

## acceptance

- every result row records run id, task id, model id, context hash, input tokens, output tokens, latency, cost, and verifier output.
- every planned row is present or explicitly blocked.
- no protected file changes and no unresolved driver errors.
- `bin/check` remains offline and exits 0.
- the final report reconciles token and cost totals with the rows.
- charts, heuristic cards, samples, and storyboards are generated from the rows.
- the report states what was not measured and what remains unverified.

## not in scope

- gpu hosting, full training, or fine-tuning. recipe inspection and local dataset validation are in scope; a gpu training job is not funded.
- non-ergo models.
- coding-harness integration.
- production deployments.
- mid-run task, prompt, or policy changes.
- public blog or video publication without approval and redaction.
- claims from a single run or a small task set beyond the measured evidence.
