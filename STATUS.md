# status

## 2026-12-02

- created private repository `BryanChasko/ergo`. planning prs are merged; implementation has not started. the roadmap and pilot are documented in this repository.
- verified `amazon-ergo` in `kiro-cli chat --list-models --format json`: 1,048,576-token context in the model card, 1.2x credit multiplier in kiro.
- added a standard-library probe, offline tests, pre-push check, and the evaluation manifest in `evals/tasks.json`.
- `python3 -m ergo_lab smoke` exited 0 in 10.975 seconds. stdout was `ergo-ok`; the command used `--trust-tools=` and granted no tools.
- fixed `bin/install-hooks` after it followed global `core.hooksPath` and overwrote the host pre-push hook. it now installs only under the repository common git directory. the regression test fails against the old installer and passes against the fix. the restored host hook checksum stayed `9bbe8c5ee7183148386439b6f636ddebce3edff0c03192157e65eaa35f836f04`.
- added `docs/agent-toolbox-roadmap.md`: fixture-first delivery, the open-weight adoption ladder, purpose-built agents, model routing, local and ec2 compute profiles, agent runtime versus model hosting, and the customization path.
- added `docs/moodle-agent-pilot.md` as a deferred stress test: a 30-task gold-set design with six candidate sources, six project skills, five model arms, and a held-out advance gate.
- revised `docs/rag-eval-plan.md`: fixture hello world before real-task extraction, small models as first-class arms, controlled generation separate from agentic tool use, and bedrock, agentcore, sagemaker customization, and self-hosting in separate lanes.
- local ollama is installed with several small models, but no project model is pinned and no open-weight inference has run. the first open-weight milestone is the fixture hello world.

## next

1. implement phase 1: the offline fixture pipeline with tiny seed/reference/verifier fixtures, corpus, retrieval, context artifacts, prompt builder, output parser, verifier adapter, result rows, and report.
2. implement phase 2: pin one small open-weight model in the local runtime and run the fixture hello world. then add the bedrock client and dry run, and run the same fixtures after preflight with `--profile jitsi-video-hosting --region us-west-2` and an explicit budget.
3. after the fixture gate, extract real tasks that already have verifiers. ec2 and lambda come first; moodle extraction stays deferred until the bounded real-task agent gate passes.
4. run controlled real-task matrices only after the offline gates pass and a live budget is set.
5. keep the december 17 ember workshop meta-only. use ergo for preparation and checks, not image judging.

## not done

- no rag implementation, bedrock calls, aws api calls, or open-weight model run.
- no moodle gold-task extraction. it is deferred until the fixture and bounded real-task gates pass.
- no self-hosted model run and no validated gpu sizing.
- no changes to the restored global hook, `meta-ember-make-my-cat`, either coding harness, the moodle extension, or the cloud del norte website.
- no live attendee path, image evaluation, lora training, trainium work, or deployment.
