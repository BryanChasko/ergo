# status

## 2026-12-02

- created private repository `BryanChasko/ergo`. pr 1 and pr 2 are merged.
- verified `amazon-ergo` in `kiro-cli chat --list-models --format json`: 1,000,000-token context, 1.2x credit multiplier.
- added a standard-library probe, offline tests, pre-push check, and the evaluation plan in `evals/tasks.json`.
- `python3 -m ergo_lab smoke` exited 0 in 10.975 seconds. stdout was `ergo-ok`; the command used `--trust-tools=` and granted no tools.
- fixed `bin/install-hooks` after it followed global `core.hooksPath` and overwrote the host pre-push hook. it now installs only under the repository common git directory, and a regression test uses a fake global hooks path.

## next

1. merge the hook fix and verify the restored global hook checksum is unchanged.
2. resume `agent/20261202-ergo-rag-plan` and implement phase 1: offline corpus, lexical and vector retrieval, context artifacts, and lambda gold tests.
3. keep the december 17 ember workshop meta-only. use ergo for preparation and checks, not image judging.

## not done

- no bedrock or aws calls.
- no self-hosted model run and no gpu sizing claim.
- no changes to the restored global hook, `meta-ember-make-my-cat`, either coding harness, or the cloud del norte website.
- no live attendee path, image evaluation, lora training, trainium work, or deployment.
