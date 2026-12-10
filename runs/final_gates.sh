#!/usr/bin/env bash
# Run the four-host gate for all seven Ergo-repaired signs from the integration worktree.
set -euo pipefail
export ASL_IID=i-010153f385faf5098
WT=~/code/chasko-labs/signs-wt-ergo-final
RUNNER=~/.local/state/kiro-core/asl-box/blender-aws.sh
OUT=~/code/bryanchasko/ergo/runs/final-gates
mkdir -p "$OUT"
status=0
for sign in hello friend thank-you yes no question goodbye; do
	echo "=== gate $sign ==="
	if "$RUNNER" "final-gate-$sign" "$WT" "set -euo pipefail; export BLENDER=/root/bin/blender-x; python3 scripts/reference/gate_sign.py --sign $sign --ref tests/.ergo-$sign/ref.json --repo . | tee \"\$OUT/gate.txt\""; then
		cp "/tmp/blender-final-gate-$sign/gate.txt" "$OUT/$sign.gate.txt"
		echo "GATE_PASS $sign"
	else
		cp "/tmp/blender-final-gate-$sign/gate.txt" "$OUT/$sign.gate.txt" 2>/dev/null || true
		echo "GATE_FAIL $sign"
		status=1
	fi
done
exit $status
