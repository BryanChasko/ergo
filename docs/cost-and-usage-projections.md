# cost and usage projections

story told in [readme](../README.md). numbers and plans in this file feed the readme sections.

status: proposed
date: 2026-12-02
owner: ergo-lab

## purpose

planning estimates for amazon ergo. this repository has no measured usage yet. every figure is a scenario, not a quote, a training recipe, or a support claim. prices were checked on 2026-12-02 for us-west-2 unless noted.

the planned study is in [ergo-experiment-plan.md](ergo-experiment-plan.md).

## bedrock base model

the base model is pretrained by amazon. there is no separate untrained sku and no customization charge for using it as-is. bedrock is on-demand per token, with no hourly endpoint charge and no cost when idle.

| profile                  | input per 1m tokens | output per 1m tokens |
| ------------------------ | ------------------: | -------------------: |
| `us.amazon.ergo-1.0`     |               $1.10 |                $3.30 |
| `global.amazon.ergo-1.0` |               $1.00 |                $3.00 |

ergo always reasons, and reasoning tokens are billed as output. the visible answer is not the whole cost.

```text
cost = input_tokens / 1,000,000 * input_rate
     + output_tokens / 1,000,000 * output_rate
```

source: [bedrock model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html).

## developer usage

these are model calls, not human prompts. one coding task can generate 10 to 50 calls in an agent loop as the agent reads, edits, tests, and retries. assumptions: 22 workdays per month, repeated context in input, and reasoning in output.

| pattern     | calls/day | input/call | output/call | us cost/day | us/22 days | global/22 days |
| ----------- | --------: | ---------: | ----------: | ----------: | ---------: | -------------: |
| light       |        20 |         8k |          1k |       $0.24 |      $5.32 |          $4.84 |
| active      |        60 |        20k |          3k |       $1.91 |     $42.11 |         $38.28 |
| heavy agent |       150 |        50k |          8k |      $12.21 |    $268.62 |        $244.20 |
| stress test |       300 |       100k |         15k |      $47.85 |  $1,052.70 |        $957.00 |

monthly token volume ranges from 3.52m input and 0.44m output for light use to 660m input and 99m output for stress testing. the global profile is about 9 percent cheaper on these mixes.

### agent-loop examples

| run                            | calls | input tokens | output tokens | us cost | global cost |
| ------------------------------ | ----: | -----------: | ------------: | ------: | ----------: |
| 100 controlled tasks           |   100 |           3m |          0.5m |   $4.95 |       $4.50 |
| 100 agent tasks, 20 calls each | 2,000 |          20m |            2m |  $28.60 |      $26.00 |
| same agent run, 3 repetitions  | 6,000 |          60m |            6m |  $85.80 |      $78.00 |
| 1,000-request batch            | 1,000 |          20m |            3m |  $31.90 |      $29.00 |

the controlled run assumes one call per task at 30k input and 5k output. the agent run assumes 20 calls per task at 10k input and 1k output. three repetitions multiply the agent run by three.

actual usage can move several-fold with context re-sends, retries, and reasoning tokens. measure 10 representative tasks and extrapolate before setting a budget.

## out-of-box versus tailored

the paired study design, task qualification gate, artifact schemas, and visualization pipeline are in [ergo-study-protocol.md](ergo-study-protocol.md). the comparison uses the same tasks, model, sampling, and verifiers for both arms.

| metric                 | out-of-box | tailored |    delta |
| ---------------------- | ---------: | -------: | -------: |
| pass at 1              |   measured | measured | measured |
| pass at 3              |   measured | measured | measured |
| calls per task         |   measured | measured | measured |
| input tokens per task  |   measured | measured | measured |
| output tokens per task |   measured | measured | measured |
| p50 and p95 latency    |   measured | measured | measured |
| cost per attempt       |   measured | measured | measured |
| cost per passed task   |   measured | measured | measured |
| human review minutes   |   measured | measured | measured |
| regressions            |   measured | measured | measured |

```text
cost_per_passed = total_arm_cost / passed_tasks
savings_per_passed = baseline_cost_per_passed - tailored_cost_per_passed
savings_fraction = savings_per_passed / baseline_cost_per_passed
monthly_savings = tasks_per_month * savings_per_passed - fixed_monthly_cost
break_even_tasks = one_time_setup_cost / savings_per_passed
```

one-time costs are task qualification, prompt work, retrieval setup, and content preparation. recurring costs are bedrock tokens, optional hosting, and storage. tailored context can increase input tokens while reducing retries. the decision metric is cost per passed task and human review time, not token price alone.

## hosting projection

open-weight hosting is separate from bedrock. the managed-first candidate is a sagemaker ai live endpoint with lmi and vllm on `ml.p5en.48xlarge`. the fallback is ec2 `p5e.48xlarge` with vllm or sglang.

| path      | instance           | usd/hour | 1 hour | 2 hours | 4 hours |
| --------- | ------------------ | -------: | -----: | ------: | ------: |
| sagemaker | `ml.p5en.48xlarge` |   72.795 |  72.80 |  145.59 |  291.18 |
| ec2       | `p5e.48xlarge`     |   63.296 |  63.30 |  126.59 |  253.18 |
| ec2       | `p6-b200.48xlarge` | 113.9328 | 113.93 |  227.87 |  455.73 |

rates come from the public [ec2 price map](https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/US%20West%20%28Oregon%29/Linux/index.json) and [sagemaker us-west-2 offer file](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSageMaker/current/us-west-2/index.json). the sagemaker offer file lists `ml.p5en.48xlarge` hosting and does not list `ml.p5e.48xlarge` hosting or a p6-b200 hosting rate. confirm the account and region rate in the [aws pricing calculator](https://calculator.aws/) before execution.

a live endpoint bills while `InService`, even when idle. the smoke deletes the endpoint and endpoint configuration in the same run. no endpoint is left running between evaluation runs.

## training projection

training is a separate job from hosting. it has its own instance type, node count, duration, checkpoints, and storage. a training job does not create an endpoint, and an endpoint does not include training.

the official recipe fixes the topology, but duration, total cost, and serverless support remain unverified. the table is a scenario envelope, not a training plan. the sagemaker p6 figure is a training rate, not a hosting rate.

rates checked on 2026-12-02 from the [sagemaker us-west-2 offer file](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSageMaker/current/us-west-2/index.json): `ml.p5en.48xlarge` training is $72.795 per node-hour and `ml.p6-b200.48xlarge` training is $131.02272 per node-hour.

the official sft lora recipe uses 4 `ml.p6-b200.48xlarge` nodes, 32 b200 gpus total, bf16 base weights, a 16,384-token sequence, and 2 epochs. the four-node column below is the recipe topology. one-node rows are sensitivity scenarios only.

| path               | instance              | usd/node-hour | 4h one node | 24h one node | 24h four nodes |
| ------------------ | --------------------- | ------------: | ----------: | -----------: | -------------: |
| sagemaker training | `ml.p5en.48xlarge`    |        72.795 |      291.18 |     1,747.08 |       6,988.32 |
| ec2 training       | `p5e.48xlarge`        |        63.296 |      253.18 |     1,519.10 |       6,076.42 |
| sagemaker training | `ml.p6-b200.48xlarge` |     131.02272 |      524.09 |     3,144.55 |      12,578.18 |
| ec2 training       | `p6-b200.48xlarge`    |      113.9328 |      455.73 |     2,734.39 |      10,937.55 |

total training compute is `node_count * hours * usd_per_node_hour`. the four-node column is the official recipe topology; one-node rows are sensitivity scenarios. full fine-tuning memory, optimizer state, checkpoint size, data, and storage are not estimated. the official recipe is parameter-efficient lora.

the official recipe topology costs `4 * $131.02272 = $524.09` per hour. a 100-dollar budget buys about 11.4 minutes, before storage and data transfer. that is not a useful fine-tune and may not cover startup and one complete step.

| topology                  | usd/hour | 30 minutes | 1 hour |  4 hours |  24 hours |
| ------------------------- | -------: | ---------: | -----: | -------: | --------: |
| 4 x `ml.p6-b200.48xlarge` |   524.09 |     262.05 | 524.09 | 2,096.36 | 12,578.18 |

the [serverless sequence-length table](https://docs.aws.amazon.com/sagemaker/latest/dg/customizing-models-sequence-lengths.html) does not list ergo. serverless customization is unverified for ergo. confirm token-priced serverless training in the console or api first; treat serverless training as unverified until that confirmation lands.

sagemaker training jobs bill until completion or stop. use `StopTrainingJob` on timeout or failure and verify no job remains `InProgress`. ec2 training instances are terminated in the same run.

## duration expectations

there is no typical ergo training time yet. the 4-hour and 24-hour rows are billing units, not predictions.

| approach                   | weight change  | duration                             | confidence and notes                                         |
| -------------------------- | -------------- | ------------------------------------ | ------------------------------------------------------------ |
| prompt and retrieval       | none           | minutes to hours for an evaluation   | high confidence; no training                                 |
| parameter-efficient tuning | small adapters | hours to days on a small dataset     | official recipe is 4 nodes and 2 epochs; duration unverified |
| full fine-tuning           | all weights    | days to weeks on multiple gpu nodes  | low confidence for ergo; no validated recipe                 |
| continued pretraining      | broad weights  | days to weeks, plus data preparation | low confidence for ergo                                      |
| pretraining from scratch   | everything     | weeks to months on a large cluster   | high confidence that this is out of scope                    |

the 626 gb mxfp4 artifact is an inference format. training would need a supported higher-precision path, gradient memory, optimizer state, activations, and checkpoints. the 55b active parameters reduce compute per token compared with a dense 1.1t model, but all experts still need memory and communication. a single-node or 4-hour full fine-tune is not a sound assumption.

## procedure

1. define the behavior and a held-out evaluation before training.
2. choose prompt/rag, adapters, full fine-tuning, or continued pretraining.
3. verify framework and license support for the exact model and precision. for ergo, start with the official sft lora recipe and validate its `messages` and `tools` schema, 16,384-token limit, and 4-node topology locally.
4. estimate memory and node count, then stage data, weights, and checkpoints.
5. run a tiny pipeline smoke to validate mechanics, not quality.
6. run the bounded job, evaluate against the untouched baseline, and tear down.
7. multiply cost by the number of experiments, not just the final run.

if training is out of scope, stop after step 2 and use the bedrock and retrieval baseline.

## zero-compute teardown

- wrap create, invoke, and verification in `try/finally`.
- for sagemaker, delete the endpoint, endpoint configuration, and model in `finally`:

```bash
aws sagemaker delete-endpoint --endpoint-name <ergo-endpoint> --profile jitsi-video-hosting --region us-west-2
aws sagemaker delete-endpoint-config --endpoint-config-name <ergo-endpoint-config> --profile jitsi-video-hosting --region us-west-2
aws sagemaker delete-model --model-name <ergo-model> --profile jitsi-video-hosting --region us-west-2
```

- poll `describe-endpoint` until it reports not found. a delete request alone is not proof.
- for ec2, terminate the instance in `finally`, poll until `terminated`, and confirm attached volumes are deleted.
- run a post-check with `list-endpoints` and `describe-instances`. an aws budget alert is a backstop, not teardown.
- for training, call `StopTrainingJob` on timeout or failure and verify no job remains `InProgress`.
- delete model artifacts from s3 if the goal is zero ongoing storage cost. otherwise record the remaining storage cost.

for recurring sporadic runs, preflight asynchronous inference with scale-to-zero. serverless inference is not a candidate: it has a 6 gb memory limit and no gpu support. sources: [asynchronous inference](https://docs.aws.amazon.com/sagemaker/latest/dg/async-inference.html) and [serverless inference](https://docs.aws.amazon.com/sagemaker/latest/dg/serverless-endpoints.html).

## exclusions and unknowns

- hosting and training tables exclude s3, ebs, data transfer, cloudwatch, and bedrock token charges.
- optimizer state, checkpoint size, data, and storage are not estimated for training.
- actual token usage and agent calls vary several-fold until measured.
- bedrock access, sagemaker container support, instance fit, quota, and ec2 capacity are unverified.
- serverless customization for ergo is unverified because the sequence-length table does not list it.
- no training recipe, node count, duration, or managed customization support is validated beyond the official 4-node sft lora recipe.
- no endpoint, training job, or weight download has been run.

## sources

- [bedrock model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html)
- [hugging face model card](https://huggingface.co/Amazon-FMR/Ergo)
- [ec2 us-west-2 price map](https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/US%20West%20%28Oregon%29/Linux/index.json)
- [sagemaker us-west-2 offer file](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSageMaker/current/us-west-2/index.json)
- [sagemaker large model inference](https://docs.aws.amazon.com/sagemaker/latest/dg/large-model-inference.html)
- [sagemaker model customization](https://aws.amazon.com/sagemaker/ai/model-customization/)
- [ergo sft lora recipe](https://github.com/aws/sagemaker-hyperpod-recipes/tree/main/hyperpod_recipes/recipes_src/fine-tuning/ergo-0_9_0/)
- [serverless sequence lengths](https://docs.aws.amazon.com/sagemaker/latest/dg/customizing-models-sequence-lengths.html)
- [sagemaker optimizer walkthrough](https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-ai-optimizer-walkthrough.html)
- [asynchronous inference](https://docs.aws.amazon.com/sagemaker/latest/dg/async-inference.html)
- [serverless inference](https://docs.aws.amazon.com/sagemaker/latest/dg/serverless-endpoints.html)
- [aws pricing calculator](https://calculator.aws/)
