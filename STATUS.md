# status

## 2026-12-02

- created private repository `BryanChasko/ergo`. pr 1, pr 2, and the hook-fix pr 3 are merged.
- verified `amazon-ergo` in `kiro-cli chat --list-models --format json`: 1,000,000-token context, 1.2x credit multiplier.
- added a standard-library probe, offline tests, pre-push check, and the evaluation plan in `evals/tasks.json`.
- `python3 -m ergo_lab smoke` exited 0 in 10.975 seconds. stdout was `ergo-ok`; the command used `--trust-tools=` and granted no tools.
- fixed `bin/install-hooks` after it followed global `core.hooksPath` and overwrote the host pre-push hook. it now installs only under the repository common git directory. the regression test uses a fake global hooks path, and the restored host hook checksum stayed unchanged.
- added `docs/rag-eval-plan.md`: application-orchestrated rag on bedrock first, self-hosted open weights second, and harness changes only after a measured gain.
- the plan separates controlled generation from agentic tool use. it defines the corpus policy, context artifacts, model arms, cost guard, gold tests, and advance gate.

## next

1. implement phase 1: offline corpus, lexical and vector retrieval, context artifacts, and lambda gold tests.
2. implement phase 2: the bedrock converse client and dry run. preflight with `--profile jitsi-video-hosting --region us-west-2`; stop on expired sso.
3. run the ec2 controlled matrix only after the offline gates pass and a live budget is set. lambda comparisons wait for gold tests and baseline credentials.
4. keep the december 17 ember workshop meta-only. use ergo for preparation and checks, not image judging.

## not done

- no rag implementation, bedrock calls, or aws api calls.
- no self-hosted model run and no gpu sizing claim.
- no changes to the restored global hook, `meta-ember-make-my-cat`, either coding harness, or the cloud del norte website.
- no live attendee path, image evaluation, lora training, trainium work, or deployment.
