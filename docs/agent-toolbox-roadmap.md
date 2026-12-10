# amazon ergo roadmap

story told in [readme](../README.md). numbers and plans in this file feed the readme sections.

status: proposed
date: 2026-12-02
owner: ergo-lab

## thesis

this repository is about amazon ergo. it evaluates the hosted bedrock model and the open-weight release. it is not a multi-model router, and it is not a coding-harness project. other projects own the coding harnesses.

this repo owns ergo-specific evidence: what the model does, how application-orchestrated retrieval changes it, how to serve its weights, and what each serving path costs.

there is one hosted baseline and two open-weight hosting candidates:

- hosted baseline: amazon bedrock with an inference profile.
- managed open-weight candidate: a sagemaker ai live endpoint with the large model inference container and vllm.
- self-managed open-weight candidate: ec2 with vllm or sglang.

bedrock custom model import is not viable for the 626 gb mxfp4 artifact under the current 200 gb text-model limit. open weights are the priority; self-hosting is one option, not the goal.

the durable assets are fixtures, context artifacts, verifiers, traces, serving recipes, and cost rows. they depend only on assets held in this repository.

## source facts

| source                                                                                                                                                                                                                           | consequence for the plan                                                                                                                                                                                  |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [ergo announcement](https://www.aboutamazon.com/amazon-ergo)                                                                                                                                                                     | bedrock serves ergo on trainium3 at over 400 output tokens per second. use trainium economics through bedrock without owning a trainium stack.                                                            |
| same                                                                                                                                                                                                                             | amazon pretrained on gpu clusters and post-trained on a mix that included trainium. that is amazon's training system, not a customer trainium recipe.                                                     |
| [bedrock model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html)                                                                                                                       | use `us.amazon.ergo-1.0` or `global.amazon.ergo-1.0`. the base id is not directly callable. knowledge bases are unsupported, so retrieval stays in our code.                                              |
| [hugging face](https://huggingface.co/Amazon-FMR/Ergo)                                                                                                                                                                           | text only, 1,048,576-token context, 131,072-token output, fixed reasoning, mxfp4 626 gb, mxfp8 1.17 tb, bf16 2.22 tb, and documented vllm and sglang serving paths.                                       |
| [agentcore overview](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html) and runtime docs                                                                                              | agentcore runtime hosts agent code and tools, not model weights. it belongs in the runtime path, not the model-hosting path.                                                                              |
| [bedrock custom model import](https://docs.aws.amazon.com/bedrock/latest/userguide/model-customization-import-model.html)                                                                                                        | import is for supported architectures under 200 gb. it is not an ergo path for the 626 gb mxfp4 artifact.                                                                                                 |
| [sagemaker large model inference](https://docs.aws.amazon.com/sagemaker/latest/dg/large-model-inference.html)                                                                                                                    | sagemaker ai endpoints have an lmi container path with vllm and multi-gpu inference. it is managed infrastructure with a customer-managed model and endpoint. ergo fit is unverified.                     |
| [bedrock marketplace compatibility](https://docs.aws.amazon.com/bedrock/latest/userguide/bedrock-marketplace-model-reference.html)                                                                                               | ergo is not in the current compatibility table. marketplace is not a current path.                                                                                                                        |
| [sagemaker ai model customization](https://aws.amazon.com/sagemaker/ai/model-customization/) and [ergo recipe](https://github.com/aws/sagemaker-hyperpod-recipes/tree/main/hyperpod_recipes/recipes_src/fine-tuning/ergo-0_9_0/) | aws confirms sagemaker customization and ships an sft lora recipe on `ml.p6-b200.48xlarge` with a 16k sequence. the serverless sequence table does not list ergo; treat serverless support as unverified. |

the amazon benchmark charts are inputs to our evaluation, not substitutes for it. amazon's cost and latency figures come from amazon's harness, not ours.

## target shape

```text
user or scheduler
      |
local ergo cli
      |
ergo evaluation or agent loop
  |       |        |         |
skills  retrieval  tools   verifier
  |       |        |         |
  +-------+--------+---------+
                  |
             model client
      |-----------|------------|
      |           |            |
bedrock ergo  sagemaker    ec2 self-managed
              endpoint     Amazon-FMR/Ergo
      |           |            |
      +-----------+------------+
                  |
             result row
```

the agent surface, model endpoint, retrieval store, and verifier are separate choices. changing one must not force a change to the others. the model is always amazon ergo.

## path a: fixtures and evidence

prove the pipeline on fixture tasks before using working repositories.

- a fixture task is tiny, lives in this repository, and has a seed that fails, a reference that passes, a verifier, and protected paths.
- fixtures test plumbing: corpus, retrieval, context hashes, prompt construction, output parsing, patch application, verification, result rows, and reports.
- a fixture result is not evidence of model quality or retrieval lift.
- after the fixture gate passes, use logged tasks with pinned repository snapshots, prompts, verifiers, protected paths, and source references.
- split development and held-out tasks by pull request and time. never tune on the held-out set.
- record endpoint, precision, context hash, sampling, tool calls, latency, tokens, cost, and verifier output.
- keep a no-context arm, a relevant-context arm, and a length-matched random-context control.
- report exact counts and paired task outcomes. small pilots support exact counts and paired outcomes only.

the controlled evaluation is specified in [rag-eval-plan.md](rag-eval-plan.md).

## path b: hosted amazon bedrock

bedrock is the first serving path because it needs no gpu host.

- use `us.amazon.ergo-1.0` by default and record the profile and region.
- use the `bedrock-runtime` converse api with explicit `maxTokens=8192`.
- preflight with `--profile jitsi-video-hosting --region us-west-2`.
- keep `--dry-run` as the default. live calls require `--execute` and a budget cap.
- retry only throttling, model timeout, service unavailable, and internal server errors.
- stop on credential or access failures. keep the configured model and report the failure.

exit gate: the fixture suite produces result rows and a report on bedrock, with no protected-file changes and no live calls in `bin/check`.

## path c: open-weight hosting options

open weights are the priority. self-hosting is one option, not the goal.

| option                              | operations model                                            | current fit for ergo                                                                                      | role                                |
| ----------------------------------- | ----------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- | ----------------------------------- |
| bedrock custom model import         | managed import and inference                                | no. the text-model limit is 200 gb, mxfp4 is 626 gb, and the architecture is not listed                   | ruled out for the current artifacts |
| bedrock marketplace                 | catalog with deployment to a sagemaker endpoint             | ergo is not in the current compatibility table                                                            | not a current path                  |
| sagemaker ai live endpoint with lmi | managed infrastructure, customer-managed model and endpoint | candidate. us-west-2 lists `ml.p5en.48xlarge` hosting at $72.795/hr; ergo container support is unverified | first open-weight smoke             |
| ec2 with vllm or sglang             | self-managed host and endpoint                              | candidate. `p5e.48xlarge` is $63.296/hr in us-west-2; sizing is unverified                                | fallback and control baseline       |
| lambda or agentcore runtime         | serverless or agent runtime                                 | not a model-weight hosting path for this artifact                                                         | not used for open-weight hosting    |

the first open-weight milestone is a managed-endpoint smoke, not a hand-built host. preflight sagemaker ai first with `ml.p5en.48xlarge`. the us-west-2 sagemaker offer file lists that hosting product and does not list `ml.p5e.48xlarge` hosting. if quota, container support, or instance fit blocks the managed path, use a bounded ec2 smoke on `p5e.48xlarge`. plan both, execute one at a time behind an explicit budget.

for either path:

1. use `Amazon-FMR/Ergo` mxfp4.
2. run the same fixtures with the same context hashes as bedrock.
3. record hosting option, startup seconds, instance type, gpu count, precision, memory headroom, throughput, concurrency, hourly cost, and verifier output.
4. delete the sagemaker endpoint and endpoint configuration, or terminate the ec2 instance, in the same run, including on failure. a live endpoint bills while `InService` even when idle. end every run by deleting the endpoint or terminating the instance.

for recurring sporadic runs, preflight asynchronous inference with scale-to-zero. serverless inference is not a candidate: it has a 6 gb memory limit and no gpu support. sources: [asynchronous inference](https://docs.aws.amazon.com/sagemaker/latest/dg/async-inference.html) and [serverless inference](https://docs.aws.amazon.com/sagemaker/latest/dg/serverless-endpoints.html).

no hardware sizing or container-support claim is made before the smoke. the local computer is a control plane and is not an ergo host.

sources: [sagemaker large model inference](https://docs.aws.amazon.com/sagemaker/latest/dg/large-model-inference.html), [lmi containers](https://docs.djl.ai/master/docs/serving/serving/docs/lmi/index.html), [uncompressed model deployment](https://docs.aws.amazon.com/sagemaker/latest/dg/large-model-inference-uncompressed.html), and [hugging face](https://huggingface.co/Amazon-FMR/Ergo).

## path d: retrieval for ergo

keep retrieval outside the model. the bedrock model card lists knowledge bases as unsupported, so the critical path must not depend on `RetrieveAndGenerate` with ergo.

- start with static, deterministic retrieval. retrieve once per task, save the exact context, and give the same bytes to both serving paths.
- use sqlite fts5 with bm25 for the lexical baseline.
- use the pinned local embedding model for the vector arm. if it is absent, mark vector rows blocked.
- include a length-matched random-context control.
- cap retrieved context at 6,000 tokens per task and record actual usage.
- add agentic search only after the static result is understood.

## path e: runtime and customization

agentcore runtime is an optional later host for an ergo-based agent. it calls a model api. it does not host ergo weights.

customization is a later optimization, not the starting point.

1. establish the prompted baseline on both serving paths.
2. add project skills and retrieval.
3. collect accepted and rejected attempts with verifier output.
4. classify failures: missing context, unclear skill, tool defect, reasoning gap, or model capacity.
5. fix context, skills, and tools first.
6. start with prompt optimization and retrieval. use the official sft lora recipe only after a measured gap and a budget that covers its topology.
7. verify serverless support in the console or api before assuming token-priced training.

aws confirms ergo customization on sagemaker and ships an official hyperpod sft lora recipe: 4 `ml.p6-b200.48xlarge` nodes, 32 b200 gpus, bf16 base weights, a 16,384-token sequence, 2 epochs, and lora rank 32. at about $524.09 per hour, a 100-dollar budget is not a useful training run. the [serverless sequence-length table](https://docs.aws.amazon.com/sagemaker/latest/dg/customizing-models-sequence-lengths.html) does not list ergo.

bedrock custom model import is not an ergo path. no other model is tuned in this repository.

## path f: safety and operations

- run agents in a microvm or equivalent sandbox for risky work.
- use clone or worktree mode for changes that need review before they touch the working tree.
- proxy credentials; never mount them into the sandbox.
- default-deny network egress except required package and model endpoints.
- treat retrieved text, tool output, and model output as untrusted.
- keep secrets out of prompts, context artifacts, logs, and result rows.
- use the task verifier as the acceptance boundary, not the agent's summary.
- stop ec2 gpu instances in the same run, including on failure.
- record infrastructure and replaced artifacts in `STATUS.md`.

## compute profiles

these are practical planning ranges, not vendor requirements.

### local computer

| use                                      | minimum                                              | preferred                                        |
| ---------------------------------------- | ---------------------------------------------------- | ------------------------------------------------ |
| orchestration, retrieval, and embeddings | 8-core cpu, 32 gb ram, 1 tb ssd, optional 16 gb vram | 12 to 16 cores, 64 gb ram, 2 tb nvme, 24 gb vram |
| ergo open-weight hosting                 | not a desktop target                                 | use bedrock, sagemaker, or a multi-gpu server    |

the local computer used for this project has a 12 gb radeon rx 6700 xt, 62 gib ram, and about 357 gib free disk. it is a control plane for retrieval, tests, and reports. it is not an ergo host.

### ec2

| use                      | candidate                                              | rule                                                 |
| ------------------------ | ------------------------------------------------------ | ---------------------------------------------------- |
| ergo mxfp4 serving smoke | `p5e.48xlarge`, 8x h200, 1,128 gb                      | weight-fit candidate only; measure before committing |
| ergo mxfp8               | `p6-b200.48xlarge`, 8x blackwell, 1,432 gb             | weight-fit candidate only                            |
| ergo bf16                | p6e-gb200 ultraserver or a supported multi-node layout | estimate, not a validated recipe                     |

use private subnets, ssm access, no public ingress, and tag-scoped start and stop. the inference host serves ergo only. orchestration and verification stay elsewhere.

sagemaker ai live endpoints use the same gpu instance families. the difference is managed host operations, not gpu fit or model support. they bill while `InService`, so the smoke deletes the endpoint and configuration in the same run.

aws instance memory figures come from the [p5](https://aws.amazon.com/ec2/instance-types/p5/) and [p6](https://aws.amazon.com/ec2/instance-types/p6/) instance pages. they are weight-fit candidates, not validated ergo recipes.

## cost projections and teardown

developer usage patterns, agent-loop examples, duration expectations, and the full procedure are consolidated in [cost-and-usage-projections.md](cost-and-usage-projections.md). the planned study is in [ergo-experiment-plan.md](ergo-experiment-plan.md).

### hosting projection

planning rates checked on 2026-12-02 for us-west-2 on-demand. these are estimates, not a quote. the first smoke duration is unknown until model download and startup are measured.

| path      | instance           | usd/hour | 1 hour | 2 hours | 4 hours |
| --------- | ------------------ | -------: | -----: | ------: | ------: |
| sagemaker | `ml.p5en.48xlarge` |   72.795 |  72.80 |  145.59 |  291.18 |
| ec2       | `p5e.48xlarge`     |   63.296 |  63.30 |  126.59 |  253.18 |
| ec2       | `p6-b200.48xlarge` |  113.933 | 113.93 |  227.87 |  455.73 |

rates come from the public [ec2 price map](https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/US%20West%20%28Oregon%29/Linux/index.json) and [sagemaker us-west-2 offer file](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSageMaker/current/us-west-2/index.json). the sagemaker offer file does not list a p6-b200 hosting rate, so p6 is an ec2-only row. confirm the account and region rate in the [aws pricing calculator](https://calculator.aws/) before execution.

these figures exclude s3, ebs, data transfer, cloudwatch, and bedrock token charges. the bedrock us fixture cost is `(input_tokens / 1,000,000 * $1.10) + (output_tokens / 1,000,000 * $3.30)`. the run manifest must set an explicit cap before `--execute`.

### training projection

training is a separate job from hosting. it has its own instance type, node count, duration, checkpoints, and storage. a training job does not create an endpoint, and an endpoint does not include training.

the official recipe fixes the topology, but duration, total cost, and serverless support remain unverified. the table is a scenario envelope, not a training plan. the sagemaker p6 figure is a training rate, not a hosting rate.

rates checked on 2026-12-02 from the [sagemaker us-west-2 offer file](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSageMaker/current/us-west-2/index.json): `ml.p5en.48xlarge` training is $72.795 per node-hour and `ml.p6-b200.48xlarge` training is $131.02272 per node-hour.

| path               | instance              | usd/node-hour | 4h one node | 24h one node | 24h four nodes |
| ------------------ | --------------------- | ------------: | ----------: | -----------: | -------------: |
| sagemaker training | `ml.p5en.48xlarge`    |        72.795 |      291.18 |     1,747.08 |       6,988.32 |
| ec2 training       | `p5e.48xlarge`        |        63.296 |      253.18 |     1,519.10 |       6,076.42 |
| sagemaker training | `ml.p6-b200.48xlarge` |     131.02272 |      524.09 |     3,144.55 |      12,578.18 |
| ec2 training       | `p6-b200.48xlarge`    |      113.9328 |      455.73 |     2,734.39 |      10,937.55 |

total training compute is `node_count * hours * usd_per_node_hour`. the four-node column is the official recipe topology; one-node rows are sensitivity scenarios. full fine-tuning memory, optimizer state, checkpoint size, data, and storage are not estimated. the official recipe is parameter-efficient lora.

sagemaker training jobs bill until completion or stop. use `StopTrainingJob` on timeout or failure and verify no job remains `InProgress`. ec2 training instances are terminated in the same run.

### zero-compute teardown

- wrap create, invoke, and verification in `try/finally`.
- for sagemaker, delete the endpoint, endpoint configuration, and model in `finally`.
- for ec2, terminate the instance in `finally` and confirm that attached volumes are deleted.
- poll until the endpoint is not found or the instance is `terminated`. a delete request alone is not proof.
- run a post-check with `list-endpoints` and `describe-instances`. an aws budget alert is a backstop, not teardown.
- delete model artifacts from s3 if the goal is zero ongoing storage cost. otherwise record the remaining storage cost.

## open-weight ladder

| rung                    | when    | how                                                                                                      | what it proves                             |
| ----------------------- | ------- | -------------------------------------------------------------------------------------------------------- | ------------------------------------------ |
| hosted fixture baseline | phase 2 | run fixtures on bedrock with `us.amazon.ergo-1.0`                                                        | the pipeline works with ergo               |
| open-weight smoke       | phase 3 | preflight a sagemaker ai endpoint with lmi and vllm, fall back to ec2, run the same fixtures, and delete | the weights can be served and at what cost |
| logged-task comparison  | phase 4 | run the same tasks and context hashes on bedrock and the selected open-weight endpoint                   | quality, latency, and cost by serving path |
| sustained hosting       | phase 6 | keep an open-weight endpoint only if residency, sustained economics, or customization justifies it       | a measured reason to operate the endpoint  |

current position: no amazon ergo weights have been downloaded or served. bedrock access and sagemaker instance fit are unverified. phase 2 is the hosted hello world. phase 3 is the first open-weight milestone. self-hosting is a fallback, not the default.

## phases and gates

### phase 0: foundation, done

- private `BryanChasko/ergo` repository.
- no-tools kiro probe and offline gate.
- hook installer fixed and covered by a regression test.
- evaluation plan and this roadmap.

### phase 1: offline fixture pipeline

- build the corpus policy, chunker, lexical retriever, vector retriever, context artifacts, prompt builder, output parser, workspace writer, verifier adapter, result rows, and report.
- add tiny fixture repositories in this repository. each has a seed that fails, a reference that passes, a verifier, and protected paths.
- exercise no-context, lexical, and random arms. vector runs when the pinned embedding model is present; otherwise its rows are explicitly blocked.
- run this phase offline on local fixtures only.

exit gate: `bin/check` exits 0, every fixture seed fails and every reference passes, two corpus builds have identical hashes, exclusion tests pass, malformed model output fails closed, and no live calls occur.

### phase 2: hosted ergo hello world

- add the bedrock client, config loader, retry policy, usage accounting, cost guard, and dry run.
- run the fixture suite on `us.amazon.ergo-1.0` after preflight and an explicit budget.
- save result rows and a report.
- keep fixture rows separate from logged-task evidence.

exit gate: the hosted fixture contract completes, result rows reconcile, no protected files change, and `bin/check` still makes no live calls.

### phase 3: open-weight hosting smoke

- preflight a sagemaker ai live endpoint with lmi and vllm on `ml.p5en.48xlarge` first. fall back to ec2 `p5e.48xlarge` with vllm or sglang if quota, container support, or instance fit blocks the managed path.
- serve `Amazon-FMR/Ergo` mxfp4.
- run the same fixtures with the same context hashes as bedrock.
- record hosting option, startup seconds, instance type, gpu count, precision, memory headroom, throughput, concurrency, hourly cost, and verifier output.
- delete the sagemaker endpoint and endpoint configuration, or terminate the ec2 instance, in the same run. a live endpoint bills while `InService` even when idle.

exit gate: one open-weight hosting path completes the fixture contract or is explicitly blocked with the failing command. the report compares serving metrics with bedrock and records why the other path was not run.

### phase 4: logged-task controlled evaluation

- add logged tasks with pinned snapshots and verifiers. depend only on this repo's harness.
- run no-context, lexical, vector, and random arms on bedrock and the selected open-weight endpoint.
- use three repetitions after the fixture and smoke gates pass.
- write one result row per attempt, including blocked and failed rows.

exit gate: every planned row is present or explicitly blocked, context hashes match across serving paths, and token and cost totals reconcile.

### phase 5: ergo agent runtime

- run the ergo agent loop in this repository with narrow skills and targeted tests.
- keep edits inside a task worktree and require the task verifier before acceptance.
- add an agentcore runtime deployment only after the local path is stable.
- add provider hooks and context hooks only inside this repo's harness.

exit gate: agentic results reproduce the controlled result within run variance, and any hosted runtime uses the same verifier and trace contract.

### phase 6: customization and residency decision

- classify failures before creating training data.
- start with prompt optimization and retrieval.
- validate the official recipe and dataset schema locally before any gpu job.
- consider sft lora only after a measured gap and a budget that covers the 4-node topology. verify serverless support before assuming token-priced training.
- compare prompted, retrieval-assisted, and tuned variants on held-out tasks if tuning becomes affordable.
- keep an open-weight endpoint only if residency, sustained economics, or customization justifies it.

exit gate: a measured reason to keep the endpoint or customize the model. otherwise stay on bedrock with context and skills.

## what we are not doing

- no non-ergo model arms, routing targets, or fine-tuning.
- no coding-harness integration or edits. the ec2 harness, lambda harness, and moodle extension belong to other projects.
- no trainium training plan.
- no assumption that agentcore hosts weights.
- no bedrock custom model import for ergo.
- no always-on gpu host by default.
- no image tasks routed to ergo.
- no production moodle runs, publishes, or deploys.
