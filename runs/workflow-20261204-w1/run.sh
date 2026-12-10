#!/usr/bin/env bash
# workflow runner: one ergo fleet per stage, then the stage checks. evidence stays in this folder.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
ergo=~/code/bryanchasko/ergo
stage="${1:?stage name}"
cd "$ergo"
ASL_IID=i-010153f385faf5098 python3 -m ergo_lab.agent --manifest "$here/$stage.jsonl" --out "$here/$stage" \
	--workers 3 --profile jitsi-video-hosting --region us-west-2 --max-tokens "${MAX_TOKENS:-16384}" --max-total-tokens 6000000 \
	>"$here/$stage.fleet.json" 2>&1
echo "fleet_exit=$?" >"$here/$stage.checks.txt"
python3 - "$here" "$stage" <<'PY' >>"$here/$stage.checks.txt" 2>&1
import json, subprocess, sys
here, stage = sys.argv[1], sys.argv[2]
wf = json.load(open(f"{here}/workflow.json"))
st = next(s for s in wf["stages"] if s["name"] == stage)
for cwd, cmd in st["checks"]:
    p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=600)
    print(f"== {cmd} (cwd {cwd}) exit={p.returncode}")
    print((p.stdout + p.stderr)[-1500:])
PY
echo done >>"$here/$stage.checks.txt"
