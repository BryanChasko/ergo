# status

## 2026-12-02

- created private repository `BryanChasko/ergo`. pr 1 through pr 4 are merged. the roadmap and pilot are documented in this repository.
- verified `amazon-ergo` in `kiro-cli chat --list-models --format json`: 1,048,576-token context in the model card, 1.2x credit multiplier in kiro.
- added a standard-library probe, offline tests, pre-push check, and the evaluation manifest in `evals/tasks.json`.
- `python3 -m ergo_lab smoke` exited 0 in 10.975 seconds. stdout was `ergo-ok`; the command used `--trust-tools=` and granted no tools.
- fixed `bin/install-hooks` after it followed global `core.hooksPath` and overwrote the host pre-push hook. it now installs only under the repository common git directory. the regression test fails against the old installer and passes against the fix. the restored host hook checksum stayed `9bbe8c5ee7183148386439b6f636ddebce3edff0c03192157e65eaa35f836f04`.
- added `docs/agent-toolbox-roadmap.md`: purpose-built agents, model routing, local and ec2 compute profiles, agent runtime versus model hosting, and the customization path.
- added `docs/moodle-agent-pilot.md`: a 30-task gold-set design with six candidate sources, six project skills, five model arms, and a held-out advance gate.
- revised `docs/rag-eval-plan.md`: small models are first-class arms, controlled generation stays separate from agentic tool use, and bedrock, agentcore, sagemaker customization, and self-hosting have separate lanes.

## next

1. implement phase 1: offline corpus, lexical and vector retrieval, context artifacts, and lambda gold tests.
2. extract the 30 moodle gold tasks and prove each seed fails and each reference solution passes.
3. implement phase 2: the bedrock converse client and dry run. preflight with `--profile jitsi-video-hosting --region us-west-2`; stop on expired sso.
4. run the ec2 and moodle controlled matrices only after the offline gates pass and a live budget is set.
5. keep the december 17 ember workshop meta-only. use ergo for preparation and checks, not image judging.

## not done

- no rag implementation, bedrock calls, or aws api calls.
- no self-hosted model run and no validated gpu sizing.
- no changes to the restored global hook, `meta-ember-make-my-cat`, either coding harness, the moodle extension, or the cloud del norte website.
- no live attendee path, image evaluation, lora training, trainium work, or deployment.
