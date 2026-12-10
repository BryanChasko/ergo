# bedrock ergo fleet field notes

status: measured
date: 2026-12-05
owner: ergo-lab

measured behavior of amazon ergo on amazon bedrock for fleet work. a reader with no local checkout history can follow this file alone. story told in [readme](../README.md). this file carries the metered rows behind the readme.

no private paths or account ids appear here. the call and task rows behind every number below are committed under `runs/` and rolled up in `runs/ledger/` ([run logs](run-logs.md)).

## what bedrock serves

- model ids: `us.amazon.ergo-1.0` or `global.amazon.ergo-1.0`. the base id is not directly callable. always name the inference profile on every call and record the profile and region.
- input and output: text in and text out only. an image content block is rejected. a negative test with an image block proves the limit from observed error, not from a doc claim.
- api: `bedrock-runtime` converse with explicit `maxTokens` on every call. the cli invocation uses a named profile and region on every call. no credential is read, written, or placed in the request.
- parameters: the temperature field is rejected on both profiles, at 0.2 and 1.0 (`runs/ergo-temperature-20261210-r1/`). omit it. the converse runs here set no reasoning effort; the aws model card shows `reasoning_effort` from low to max on chat completions, and `none` returns http 400.
- structured output and tool use: both work. a forced tool use that requires a named tool returns a tool use block with the arguments, instead of free text to parse.
- streaming, cache counters, and metering: the converse response carries usage, metrics, and stop reason. every attempt logs status, tokens, seconds, and image count or the text equivalent when no images exist.

## why api-only performance is prompt and tooling work

the hosted endpoint fixes the weights and sampler, and reasoning cannot be turned off. we cannot change any of them without moving to open-weight hosting. there is no local sampler to tune, no logit edit, and no attempt to disable reasoning.

that leaves five levers, and measured runs hit all five:

1. task shape: keep one bounded task per worker and cap the reasoning the prompt invites.
2. output budget: set `maxTokens` for the task class, because ergo reasons before it acts. an undersized budget truncates mid-thought and yields no tool call.
3. context: stage the exact files the run needs and name them in the prompt. give the agent its staged context at turn one, with zero search turns spent on discovery.
4. parallelism with a budget: fan out independent workers under one token budget. keep one writer per output. run a deterministic audit so every candidate is judged exactly once.
5. verifier at the tool boundary: the agent writes, a local tool or test runs, and only then does the next turn start. a summary never counts as a pass.

## measured costs and latencies

pricing used in this repository code matches the model card for the profiles in use:

| profile                  | input per 1m tokens | output per 1m tokens |
| ------------------------ | ------------------: | -------------------: |
| `us.amazon.ergo-1.0`     |               $1.10 |                $3.30 |
| `global.amazon.ergo-1.0` |               $1.00 |                $3.00 |

cost is `input_tokens / 1,000,000 * input_rate + output_tokens / 1,000,000 * output_rate`, plus cache read and cache write when present. reasoning tokens count as output, so the visible answer alone understates cost.

measured rows at `us.amazon.ergo-1.0` in us-west-2:

- hello smoke: 68 input tokens, 67 output tokens, 841 ms, about $0.0003. proves the call path and metering.
- tool-use judge call at `maxTokens` 1024: about 195 input tokens, about 775 output tokens, about $0.0025 per call. single call reaches tool use. an 8-way parallel shard at `maxTokens` 256 failed 7 of 8 with output capped and no tool call. wall for the 8-way fleet at the larger budget was 4.3 seconds.
- vision arm on a composite with a strict enum schema: 1813 input tokens, 46 output tokens, 1.84 seconds, all pass. the same subject as a single view with a loose schema misjudged a known good pose, 1257 input tokens and 85 output tokens of blanket fail. the composite plus strict schema design carries the task.
- agent runs over 13 tasks: 187 turns total, 7 done and 6 blocked, $0.9018 in direct model cost. done tasks cluster at 7 to 17 turns and $0.0195 to $0.0925. blocked tasks cluster at 14 to 24 turns and $0.038 to $0.1737. a blocked run spends more and delivers nothing.
- docs fleet over 6 runs and 14 tasks: $2.0389 in logged model calls. one unsharded whole file audit wrote nothing in 24 turns. three fixed 220 line shards finished in 5 turns each.

vendor figures for throughput and benchmark scores exist on the model card. we claim only the metered rows above.

## maxTokens floor rules

ergo reasons before it acts. the evidence is consistent:

- structured or tool-use calls need `maxTokens` at or above 1024. at 256 the run returns capped output with no tool call. keep scorecard prompts at `maxTokens` 1024 or above; lower the floor only after a run proves the lower value.
- long code or report tasks need 16384 or more. at 8192 and 16384 mid-task truncation appears. a retry that feeds the error back and doubles to 32768 finished in 6 turns where 16384 stopped on the cap. the agent harness retries a turn once on `max_tokens`, asks for a short reply, doubles up to 32768, and then marks the task blocked.
- plain text chat with no tool can run at 1024. every class still states its budget explicitly; never rely on a server default.
- a truncated stop reason means increase `maxTokens`. it does not mean retry the same request unchanged.

## sharding beats whole file work

the cheapest performance lever in our runs is sharding, not a new prompt trick:

- split a large audit or rewrite into fixed shards with exact read offsets in each prompt. each shard finishes in about 5 turns. an unsharded whole file task can reach the turn cap with no output file.
- require the deliverable to be written before the midpoint of the turn cap. runs that only read, search, or edit can end blocked with no file.
- set `maxTurns` above the expected turns for the task with headroom. a run that reaches its cap ends blocked without a finish call and its spend produces no deliverable.
- bound read heavy auditors with exact offsets or a per agent token budget. dozens of read and search calls cost several times a normal run and can still end with no output.
- stage context files in the prompt. an agent that has to discover context guesses directory names and spends turns searching. naming the staged directory cuts that waste.

## hybrid text and vision fleet shape

ergo plans, codes, writes scorecards, generates candidates, ranks text, and writes docs. it does not judge pixels.

the fleet shape that works is:

- a planner writes one pipeline, the scorecard, and the contracts.
- parallel workers each take one bounded text task or one shard.
- a separate vision model judges images with the converse api.
- a deterministic audit checks that every candidate was judged exactly once, with no missing or duplicate ids.
- a usage pass records full spend before any acceptance.

companion models by job: titan text embeddings v2 turns text into retrieval vectors, nova micro sorts short text, nova pro judges pictures, and ergo does coding and docs text. measured 2026-12-09: `amazon.titan-embed-text-v2:0` returned a 1024-dimension vector in 1.9 seconds cli wall for one staged-context sentence. `us.amazon.nova-micro-v1:0` classified a readme-typo ticket as docs, 25 tokens in and 2 out in 1.4 seconds cli wall. the same on-demand call to the plain model id `amazon.nova-micro-v1:0` was rejected because it named no inference profile. no nova embedding model appeared in the amazon foundation model list for us-west-2 that day; the nova multimodal embeddings model card lists us-east-1 and us-gov-west-1, so titan handles retrieval vectors here.

for image judging, composite views plus a strict pass or fail enum beat a single view with a loose schema. the composite example above passed all checks where the single view failed. keep the same scorecard text and the same candidate set across arms so arms stay comparable.

## fleet discipline that keeps cost predictable

- one token budget for the whole fleet. the budget check runs before each attempt and each usage record adds to the total. when the budget trips the fleet stops instead of drifting.
- retry only throttling, timeout, and 5xx class errors, with exponential backoff and a named attempt counter. credential and access errors stop the run. semantic failures such as truncation change the request, not the retry count.
- log every attempt: task id, attempt number, seconds, status, usage, metrics, stop reason, estimated cost, and whether the reply is usable. a rerun only adds missing ids; it never re-judges a completed one.
- freeze the checker before workers start. workers produce candidates, the checker ranks, and a human eye or test suite accepts. model verdicts only rank; they never mark a task final.
- prefer raw converse first. a hosted agent runtime adds sessions, memory, registry view, and observability later. it does not improve token cost on its own. measure the raw fleet, then add the runtime when the delta is worth recording.

## context hygiene for fixed reasoning

- cap retrieved context and record actual usage. a planned cap of 6000 tokens per task held in this work. context increases input cost on every turn, even when the model ignores it.
- reuse staged context files across turns instead of resending a full discovery trace. promptcache counters show cache read and cache write tokens. a high cache read share is the goal: across all 633 logged bedrock calls, 82.2% of input tokens were cache reads.
- keep tool transcripts short. tool calls grow past a single argument string quickly, so the client writes the request json to a short lived file rather than a command line argument. this is a harness constraint, not a model setting.
- make microvm or worktree isolation the default for runs that can edit. the verifier, not the agent summary, is the acceptance boundary.

## reproducibility checklist for a new fleet

- name the inference profile and region on every call. record them in the manifest.
- state `maxTokens` for each task class. never share one global value blindly across chat, tool, and code tasks.
- pin prompts, scorecards, and candidate sets so arms and reruns compare.
- keep a no context arm, a relevant context arm, and a random context control when retrieval matters.
- write one result row per attempt, including blocked and failed rows. reconcile tokens and cost before any claim.
- keep image judging on a vision model. route image blocks to the vision model only; file an ergo image-block error as a routing error, separate from ergo quality.
- delete any temporary endpoint or instance in the same run, including on failure. a delete request alone is not proof; poll until the resource is gone.

## image judges

- default judge is `us.amazon.nova-pro-v1:0` on amazon bedrock. it fits pose review where stronger capability is worth more than lowest cost.
- disagreements between judge runs go to human review. nova premier, the earlier tie-break judge, is not in the aws model listing checked 2026-12-05.
- pre-screen is nova lite or nova 2 lite. it filters bulk batches only and never clears a sign. 2 lite needs one thank-you composite run before bulk use.
- lambda coder, ec2 ollama pool, and local rocm card stay text paths. none is the pose judge.

- amazon models only on amazon bedrock. never route a fleet call to a non-amazon model via bedrock.
