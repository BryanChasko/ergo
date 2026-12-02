# status

## 2026-12-02

- created private repository `BryanChasko/ergo` on branch `agent/20261202-ergo-lab`.
- verified `amazon-ergo` in `kiro-cli chat --list-models --format json`: 1,000,000-token context, 1.2x credit multiplier.
- added a standard-library probe, offline tests, pre-push check, and the evaluation plan in `evals/tasks.json`.
- `python3 -m ergo_lab smoke` exited 0 in 10.975 seconds. stdout was `ergo-ok`; the command used `--trust-tools=` and granted no tools.

## next

1. verify the bedrock model id, regions, and tool-use contract before writing a bedrock client.
2. run the six ec2 harness tasks only after the provider seam is verified. keep the lambda harness external until its output checker exists.
3. run the six ec2 harness tasks only after the provider seam is verified. keep the lambda harness external until its output checker exists.
4. keep the december 17 ember workshop meta-only. use ergo for preparation and checks, not image judging.

## not done

- no bedrock or aws calls.
- no self-hosted model run and no gpu sizing claim.
- no changes to `meta-ember-make-my-cat`, `ec2-ai-coding-harness`, `aws-serverless-ai-coding-harness`, or the cloud del norte website.
- no live attendee path, image evaluation, lora training, or deployment.
