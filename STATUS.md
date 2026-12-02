# status

## 2026-12-02

- created private repository `BryanChasko/ergo`. planning prs are merged; offline qualification is complete, and the paid study is blocked.
- offline qualification run `qualification-20261202` qualified 10 of 12 tasks. python qualified 4 of 4, mixed qualified 4 of 4, and typescript qualified 2 of 4. the shard manifests and `runs/qualification-20261202/summary.json` hold the evidence. no study manifest is frozen.
- removed the generated scratch clones and npm/cargo caches after qualification. retained the manifests, patch files, hashes, and verifier logs under `runs/qualification-20261202/`.
- qualification blockers: `ts-s3-prefix` runs `npm run check:registry` at base with exit 0 and `registry-drift: clean`; `ts-week-json` runs `npx biome check data/reinvent26/week.json` at base with exit 0 and `Checked 1 file in 14ms. No fixes applied.` both fail the required base-fail gate.
- the four mixed reference patches are authored scratch fixtures, not upstream fixes. the `mixed-scorecard-range` hole-number rule is fixture-defined and needs product review before reuse.
- scope is amazon ergo only. removed the non-ergo model arms, the ec2 and lambda harness tracks, and the moodle maintenance pilot. other projects own the coding harnesses.
- deleted `docs/moodle-agent-pilot.md`. it was created in this repository and is no longer in scope.
- verified `amazon-ergo` in `kiro-cli chat --list-models --format json`: 1,048,576-token context in the model card, 1.2x credit multiplier in kiro.
- added a standard-library probe, offline tests, pre-push check, and the evaluation manifest in `evals/tasks.json`.
- `python3 -m ergo_lab smoke` exited 0 in 10.975 seconds. stdout was `ergo-ok`; the command used `--trust-tools=` and granted no tools.
- fixed `bin/install-hooks` after it followed global `core.hooksPath` and overwrote the host pre-push hook. it now installs only under the repository common git directory. the regression test fails against the old installer and passes against the fix. the restored host hook checksum stayed `9bbe8c5ee7183148386439b6f636ddebce3edff0c03192157e65eaa35f836f04`.
- `docs/agent-toolbox-roadmap.md` now covers the hosted bedrock baseline, open-weight hosting options, retrieval, runtime, compute profiles, and phase gates.
- `docs/rag-eval-plan.md` now covers the fixture hello world, the open-weight hosting smoke, and the real-task controlled matrix.
- open weights are the first milestone after the hosted fixture hello world. preflight a sagemaker ai real-time endpoint with lmi and vllm first, then fall back to a bounded ec2 smoke. self-hosting is one option, not the goal.
- bedrock custom model import is ruled out for the current artifact: the text-model limit is 200 gb and mxfp4 is 626 gb. ergo is not in the current bedrock marketplace compatibility table.
- added [cost and usage projections](docs/cost-and-usage-projections.md): bedrock developer usage patterns, agent-loop examples, hosting and training scenarios, duration expectations, the training procedure, and zero-compute teardown. all figures are scenarios, not measured usage or a training recipe.
- added [ergo study protocol](docs/ergo-study-protocol.md): 12 candidate tasks across python, typescript, and rust projects, a base-fail/reference-pass qualification gate, paired out-of-box and tailored arms, run-once capture, generated charts, heuristic cards, samples, and blog/video storyboards. planned model spend is 32.92 dollars with a 100-dollar hard ceiling.
- added [ergo dispatch plan](docs/ergo-dispatch-plan.md): three parallel qualification shards, a single-writer live run, three analysis shards, writing and review roles, and explicit gates. added [ergo blog plan](docs/ergo-blog-plan.md): a claim-led outline, code-to-prose rules, and one visual todo per header. no visual assets are created.
- verified the official sagemaker hyperpod sft lora recipe: 4 `ml.p6-b200.48xlarge` nodes, 32 b200 gpus, bf16 weights, a 16,384-token sequence, and 2 epochs. at about 524.09 dollars per hour, it is outside the study budget. the serverless sequence-length table does not list ergo, so serverless customization is unverified.
- no amazon ergo weights have been downloaded or served. bedrock access, sagemaker instance fit, and ec2 gpu capacity are unverified.

## next

1. resolve the two typescript qualification inputs and run a new offline qualification gate. the live study stays blocked until all 12 tasks pass; no task manifest is frozen.
2. implement phase 1: the offline fixture pipeline with tiny seed/reference/verifier fixtures, corpus, retrieval, context artifacts, prompt builder, output parser, verifier adapter, result rows, and report.
3. implement phase 2: the bedrock client, dry run, and hosted fixture hello world. preflight with `--profile jitsi-video-hosting --region us-west-2`; stop on expired sso.
4. implement phase 3: the open-weight hosting smoke. preflight sagemaker ai with lmi and vllm on `ml.p5en.48xlarge` first, then ec2 `p5e.48xlarge` with vllm or sglang. use the same fixtures and context hashes, record startup and serving metrics and cost, and delete the endpoint and endpoint configuration or terminate the instance in the same run. a real-time endpoint bills while `InService`, even when idle. planning rates for a 2-hour smoke are $145.59 on sagemaker and $126.59 on ec2, plus storage and token charges.
5. implement phase 4: real tasks with pinned snapshots and verifiers, comparing bedrock and the selected open-weight endpoint on identical context artifacts.
6. keep the december 17 ember workshop meta-only. use ergo for preparation and checks, not image judging.

## not done

- no rag implementation, bedrock calls, aws api calls, weight downloads, or open-weight hosting run.
- no non-ergo model evaluation, routing, or fine-tuning.
- no coding-harness integration or edits.
- no changes to the restored global hook, `meta-ember-make-my-cat`, either coding harness, the moodle extension, or the cloud del norte website.
- no live attendee path, image evaluation, lora training, trainium work, or deployment.
