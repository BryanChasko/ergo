# agent toolbox roadmap

status: proposed
date: 2026-12-02
owner: ergo-lab

## thesis

build a portfolio of purpose-built agents, not one general agent that must rediscover every project on every run.

the durable asset is the loop around the model: project context, narrow tools, deterministic checks, gold tasks, traces, and a refinement path. open weights make the model layer portable and customizable. they do not supply project knowledge by themselves.

the working theory from the webdev simplified research is narrower than "small models win": a model matched to a bounded job can be fast and cheap enough, while a larger general model spends time and tokens reconstructing context. the research also records the limit. cloud models still read large contexts faster in the local-workflow comparison, and a single matched example is not a benchmark.

## what the new sources change

| source                                                                                                                              | consequence for the plan                                                                                                                                                                                                                                 |
| ----------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [ergo announcement](https://www.aboutamazon.com/amazon-ergo)                                                                        | ergo is strong, but not best on every task. amazon's own internal ai swe chart shows ergo at 65.4, behind opus 5.5 at 85.3 and gpt-6 astra at 80.8. use task-level routing, not brand-level routing.                                                     |
| same                                                                                                                                | bedrock serves ergo on trainium3 at over 400 output tokens per second. we can use trainium economics through bedrock without owning a trainium stack.                                                                                                    |
| same                                                                                                                                | amazon pretrained on gpu clusters and post-trained on a mix that included trainium. that is amazon's training system, not a customer trainium recipe.                                                                                                    |
| [bedrock model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html)                          | use `us.amazon.ergo-1.0` or `global.amazon.ergo-1.0`. the base id is not directly callable. knowledge bases are unsupported, so retrieval stays in our code.                                                                                             |
| [agentcore overview](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html) and runtime docs | agentcore runtime hosts agent code and tools, not model weights. it calls a model api. it belongs in the runtime path, not the model-hosting path.                                                                                                       |
| [sagemaker ai model customization](https://aws.amazon.com/sagemaker/ai/model-customization/)                                        | the agent-guided optimizer builds an evaluation, ranks models, and tries prompt, data, then fine-tuning. this matches our evaluation-first approach for smaller open-weight models.                                                                      |
| [bedrock custom model import](https://docs.aws.amazon.com/bedrock/latest/userguide/model-customization-import-model.html)           | import is for supported architectures under 200 gb. it is not an ergo path. consider it only for a supported smaller custom model.                                                                                                                       |
| [webdev simplified research](https://github.com/chasko-labs/writing-private/tree/main/articles/drafts/webdev-simplified-agents)     | keep always-loaded instructions small, put deterministic work in scripts, load references on demand, and use a draft-versus-final refiner loop. local notes also show that vram fit, context size, and concurrency can matter more than parameter count. |

the amazon benchmark charts are inputs to our evaluation, not substitutes for it. amazon's ai swe cost and latency figures come from amazon's task harness, not ours.

## target shape

```text
user or scheduler
      |
agent surface: kiro cli, local cli, or agentcore runtime
      |
router and policy
      |
purpose-built agent
  |       |        |         |
skills  retrieval  tools   verifier
  |       |        |         |
  +-------+--------+---------+
                  |
             model client
      |-----------|------------|
      |           |            |
small local   bedrock ergo   self-hosted
open weight    or other      open weight
              hosted model
                  |
             result row
```

the agent surface, model endpoint, retrieval store, and verifier are separate choices. changing one must not force a change to the others.

## path a: project context and skills

build the project pack before tuning a model.

- keep the always-loaded file small: project purpose, nonstandard commands, layout, and links.
- put detailed conventions in referenced documents loaded on demand.
- make each skill do one job. its description says when to use it and when not to.
- put deterministic work in scripts, not prose.
- include a gotchas section written from real failures.
- save the agent draft beside the human-corrected final. a refiner skill proposes systematic updates to the skill, and a person reviews them.
- treat every installed skill as untrusted prompt content until it is read and pinned.

the first project pack targets a bounded real task with an existing verifier. the later moodle pack can seed from `chrome-extension-moodle-uploader`: its `agents.md`, architecture guide, development guide, test commands, and status file. moodle is not the hello-world target.

## path b: evaluation and evidence

prove the pipeline on fixture tasks before extracting real gold tasks.

- a fixture task is tiny, lives in this repository, and has a seed that fails, a reference that passes, a verifier, and protected paths.
- fixtures test plumbing: corpus, retrieval, context hashes, prompt construction, output parsing, patch application, verification, result rows, and reports.
- a fixture result is not evidence of model quality or retrieval lift.
- after the fixture gate passes, build gold tasks from real work, not synthetic prompts.
- each real task has a pinned repository snapshot, prompt, verifier, protected paths, and source reference.
- split development and held-out tasks by pull request and time. never tune on the held-out set.
- use the project's own checks as the verifier.
- record model, endpoint, precision, context hash, sampling, tool calls, latency, tokens, cost, and verifier output.
- keep a no-context arm, a relevant-context arm, and a length-matched random-context control.
- report exact counts and paired task outcomes. small pilots do not support broad significance claims.

the controlled experiment is specified in [rag-eval-plan.md](rag-eval-plan.md). the deferred moodle stress test is specified in [moodle-agent-pilot.md](moodle-agent-pilot.md).

## path c: model portfolio and routing

use the smallest model that clears the task bar.

| slot             | role                                            | starting candidates                              | rule                                                   |
| ---------------- | ----------------------------------------------- | ------------------------------------------------ | ------------------------------------------------------ |
| tiny             | autocomplete, classification, routing           | 1b to 4b open-weight models                      | latency first; shrink before raising the timeout       |
| worker           | bounded edits, tests, refactors                 | 7b to 14b open-weight models                     | default for purpose-built agents after gold-task proof |
| large local      | harder edits with more context                  | 30b-class open-weight models                     | use when the worker misses and the hardware fits       |
| hosted ergo      | hard coding, long-horizon reasoning, escalation | `us.amazon.ergo-1.0` or `global.amazon.ergo-1.0` | use for difficult tasks and as a comparison point      |
| self-hosted ergo | residency, sustained economics, customization   | mxfp4 first, then other formats if justified     | only after a serving smoke and a cost case             |

exact model tags, licenses, and digests are frozen during preflight. the plan does not assume a tag from a family name.

the router starts with explicit rules, not a learned policy:

1. send bounded, well-tested work to the worker.
2. escalate on verifier failure, repeated tool errors, or low retrieval confidence.
3. send long-horizon or cross-cutting work to ergo.
4. record the route, reason, outcome, and cost.
5. change routing only from held-out evidence.

ergo is text-only. image and screenshot tasks need a different model.

## open-weight adoption ladder

open weights are a ladder, not one decision. each rung uses them differently.

| rung                          | when    | how                                                                                                         | what it proves                                                       |
| ----------------------------- | ------- | ----------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| local small-model hello world | phase 2 | serve one pinned small open-weight model through the local runtime's openai-compatible endpoint on fixtures | the pipeline runs without a hosted model api                         |
| real-task controlled eval     | phase 3 | run the same small model and bedrock ergo on identical context bytes and verifiers                          | quality, latency, and cost on real work                              |
| purpose-built worker          | phase 4 | use small-context and cascade arms after the held-out gate                                                  | lower cost per accepted change on bounded work                       |
| small-model customization     | phase 6 | tune a supported small model only after error analysis leaves a stable behavior gap                         | tuning beats context and skills on held-out cost per accepted change |
| self-hosted ergo              | phase 7 | serve mxfp4 with vllm or sglang on a multi-gpu ec2 node after a residency, economics, or customization case | a measured reason to operate the large endpoint                      |

phase 5 is runtime integration. it moves the agent surface, not the model layer, so it is not a separate open-weight rung.

the hello-world model is a pipeline fixture, not the final worker selection. pin its exact tag, digest, license, quantization, and context window during preflight. local inference avoids per-token api charges, but it is not free: record wall time and imputed cost, and leave the cost gate blocked until an hourly rate is configured.

current position: no open-weight model has run in this repository. the local computer has ollama and several small models installed, but no project model is pinned. phase 2 is the first open-weight milestone. self-hosted ergo and fine-tuning are later rungs.

## path d: runtime and hosting

keep agent runtime separate from model serving.

| layer                       | local development                     | aws path                                              | what it does not do                             |
| --------------------------- | ------------------------------------- | ----------------------------------------------------- | ----------------------------------------------- |
| agent runtime               | python cli in `ergo-lab`              | agentcore runtime for hosted agents                   | does not host model weights                     |
| managed model               | bedrock ergo through the aws sdk      | bedrock runtime with an inference profile             | does not require us to operate gpus             |
| small-model customization   | local experiments first               | sagemaker ai model customization for supported models | does not prove ergo fine-tuning support         |
| custom-weight serving       | local vllm or sglang for small models | sagemaker endpoint or ec2 for supported models        | does not make a large model fit a small machine |
| bedrock custom model import | not used for ergo                     | only for supported architectures under 200 gb         | not an ergo path                                |
| large self-hosted ergo      | not a desktop target                  | ec2 gpu node or larger layout after a smoke           | not a lambda or agentcore-runtime workload      |

agentcore runtime is a candidate for hosted purpose-built agents. its microvm compute type has no gpu, so the model must be an external api. the instances compute type can provide gpus, but that is agent compute in your account, not a managed model endpoint. direct sageMaker-endpoint provider support in the agentcore harness is unverified; use an http or openai-compatible adapter only after a smoke test. source: [agentcore runtime compute types](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-instances-how-it-works.html).

## path e: customization

customization is a later optimization, not the starting point.

1. establish the prompted baseline.
2. add project skills and retrieval.
3. collect accepted and rejected attempts with verifier output.
4. classify failures: missing context, unclear skill, tool defect, reasoning gap, or model capacity.
5. fix context, skills, and tools first.
6. fine-tune only when a stable behavior gap remains and a versioned dataset exists.

for smaller supported models, evaluate sagemaker ai model customization:

- serverless sft or dpo for the first managed experiment.
- training jobs or hyperpod only when the serverless path does not fit.
- deploy the resulting weights to bedrock or a sagemaker endpoint.
- compare prompted, rag-assisted, and tuned variants on the same held-out tasks.
- keep the tuned model only if it beats the cheaper context-and-skills arm on cost per accepted change.

the public sagemaker model tables list qwen, gemma, llama, ministral, deepseek distill, gpt-oss, and nemotron families. they do not establish ergo support. the marketing page mentions an ergo recipe, but the fetched tables do not list it. treat ergo fine-tuning on sagemaker as unverified until the console or api confirms it.

## path f: safety and operations

- run agents in a microvm or equivalent sandbox for risky work.
- use clone or worktree mode for changes that need review before they touch the working tree.
- proxy credentials; never mount them into the sandbox.
- default-deny network egress except required package and model endpoints.
- treat retrieved text, tool output, and model output as untrusted.
- keep secrets out of prompts, context artifacts, logs, and result rows.
- use the project verifier as the acceptance boundary, not the agent's summary.
- stop ec2 gpu instances in the same run, including on failure.
- record infrastructure and replaced artifacts in `STATUS.md`.

## compute profiles

these are practical planning ranges, not vendor requirements.

### local computer

| use                                                | minimum                                              | preferred                                        |
| -------------------------------------------------- | ---------------------------------------------------- | ------------------------------------------------ |
| orchestration, retrieval, embeddings, small models | 8-core cpu, 32 gb ram, 1 tb ssd, optional 16 gb vram | 12 to 16 cores, 64 gb ram, 2 tb nvme, 24 gb vram |
| 3b to 14b quantized agents                         | 16 gb vram, 32 gb ram                                | 24 gb vram, 64 gb ram, 2 tb nvme                 |
| 30b-class quantized agents                         | 24 gb vram, 64 gb ram, constrained context           | 48 gb vram, 128 gb ram, 4 tb nvme                |
| ergo self-hosting                                  | not a desktop target                                 | use bedrock or a multi-gpu server                |

apple silicon with 32 gb unified memory is a reasonable minimum for smaller agents. 64 gb is preferable.

the local computer used for this project has a 12 gb radeon rx 6700 xt, 62 gib ram, and about 357 gib free disk. it is a control plane for retrieval, tests, and smaller models. it is not an ergo host.

### ec2

| use                      | candidate                                              | rule                                                 |
| ------------------------ | ------------------------------------------------------ | ---------------------------------------------------- |
| small agents             | `g5.xlarge` or `g6.xlarge`, 24 gb gpu                  | default burst tier; stop when idle                   |
| larger local agents      | `g6e.xlarge`, 48 gb gpu                                | use when the 24 gb tier misses on memory             |
| ergo mxfp4 serving smoke | `p5e.48xlarge`, 8x h200, 1,128 gb                      | weight-fit candidate only; measure before committing |
| ergo mxfp8               | `p6-b200.48xlarge`, 8x blackwell, 1,432 gb             | weight-fit candidate only                            |
| ergo bf16                | p6e-gb200 ultraserver or a supported multi-node layout | estimate, not a validated recipe                     |

use private subnets, ssm access, no public ingress, and tag-scoped start and stop. the inference host serves models only. orchestration and verification stay elsewhere.

aws instance memory figures come from the [p5](https://aws.amazon.com/ec2/instance-types/p5/) and [p6](https://aws.amazon.com/ec2/instance-types/p6/) instance pages. they are weight-fit candidates, not validated ergo recipes.

## phases and gates

phase numbers in the linked evaluation and pilot documents are local to those documents. this roadmap owns the integration order.

### phase 0: foundation, done

- private `BryanChasko/ergo` repository.
- no-tools kiro probe and offline gate.
- hook installer fixed and covered by a regression test.
- rag evaluation plan and this roadmap.

### phase 1: offline fixture pipeline

- build the corpus policy, chunker, lexical retriever, vector retriever, context artifacts, prompt builder, output parser, workspace writer, verifier adapter, result rows, and report.
- add tiny fixture repositories in this repository. each has a seed that fails, a reference that passes, a verifier, and protected paths.
- exercise no-context, lexical, and random arms. vector runs when the pinned embedding model is present; otherwise its rows are explicitly blocked.
- do not extract lambda or moodle gold tasks in this phase.

exit gate: `bin/check` exits 0, every fixture seed fails and every reference passes, two corpus builds have identical hashes, exclusion tests pass, malformed model output fails closed, and no live calls occur.

### phase 2: model hello world

- pin one small open-weight model in the local runtime. record its exact tag, digest, license, quantization, and context window.
- run the fixtures through the local openai-compatible endpoint. this is the first open-weight milestone.
- add the bedrock client and dry run. run the same fixtures on bedrock only after preflight and an explicit budget.
- keep fixture rows separate from real-task evidence.

exit gate: the local model completes every pipeline stage and produces result rows and a report. bedrock rows are complete or explicitly blocked. context hashes match across models, no protected files change, and `bin/check` still makes no live calls.

### phase 3: real-task controlled evaluation

- extract ec2 gold paths and lambda gold tests only after the fixture gate passes.
- run the ec2 controlled matrix first. run lambda after its gold tests and baseline credentials pass.
- write the first project skills from existing docs and observed failures.
- keep moodle extraction deferred until the bounded real-task agent gate passes.

exit gate: every planned row is present or explicitly blocked, cost and token totals reconcile, and no protected files change.

### phase 4: purpose-built agent pilot

- use bounded real tasks that already have verifiers. moodle is not the hello-world target.
- run the real agent loop with narrow skills and targeted tests.
- compare small local, small plus context, ergo, ergo plus context, and a cascade.
- keep the agent read-only until its output passes the same gate as a human change.
- moodle becomes eligible only after this gate and a separate task-extraction plan.

exit gate: the cascade or small-context arm has no more than one additional held-out failure compared with ergo-context, lowers cost per accepted change by at least 30 percent, and causes no protected-file or gate regressions. if the local hourly rate is unknown, the cost gate is blocked.

### phase 5: runtime integration

- add the provider and context hook to the ec2 harness after the advance gate.
- run the real agent loop with the same turn, deadline, and repair budgets.
- deploy one hosted purpose-built agent to agentcore runtime only after the local path is stable.

exit gate: agentic results reproduce the controlled result within run variance, and the hosted path has the same verifier and trace contract.

### phase 6: customization

- collect accepted and rejected attempts.
- classify failures before creating training data.
- test a supported small open-weight model through sagemaker ai customization.
- for supported smaller models, use the customization workflow's documented deploy target: bedrock serverless inference or a sagemaker endpoint. do not route ergo through custom model import.
- compare prompted, rag-assisted, and tuned variants on held-out tasks.

exit gate: the tuned variant beats the context-and-skills arm on cost per accepted change without a held-out regression.

### phase 7: large self-hosted ergo

- run a bounded serving smoke only if residency, sustained economics, or customization justifies it.
- record instance, precision, memory headroom, throughput, concurrency, and hourly cost.
- stop the instance in the same run.

exit gate: a measured reason to keep the endpoint. otherwise stay on bedrock.

## what we are not doing

- no trainium training plan.
- no assumption that agentcore hosts weights.
- no bedrock custom model import for ergo.
- no fine-tuning before fixture evidence, real gold tasks, and error analysis.
- no moodle gold-task extraction before the fixture and bounded real-task gates.
- no always-on gpu host by default.
- no harness edits before the controlled advance gate.
- no production moodle runs, publishes, or deploys from the pilot.
- no image tasks routed to ergo.
