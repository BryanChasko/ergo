#!/usr/bin/env bash
# four-host gate for each friend candidate, all in parallel on the gpu box
set -u
H=~/code/bryanchasko/ergo/runs/workflow-20261204-w1
SRC=~/code/chasko-labs/signs-wt-friend-twist
export ASL_IID=i-010153f385faf5098
for id in cand-t25 cand-t35 cand-t45 cand-t50; do
	wt=/tmp/friend-gate-$id
	rm -rf "$wt"
	mkdir -p "$wt"
	cp -r "$SRC/scripts" "$SRC/tests" "$wt/"
	wr=$(python3 -c "import json;c=[c for c in json.load(open('$H/friend-candidates.json'))['candidates'] if c['id']=='$id'][0];print(', '.join(str(v) for v in c['wr']))")
	python3 - "$wt/scripts/blender/render_host_shots.py" "$wr" <<'PY'
import re, sys
p, wr = sys.argv[1], sys.argv[2]
s = open(p).read()
s = re.sub(r'("wr": )\([^)]*\)(?=,\n               "lhand": "X", "lsh": \(0\.0072)', '"wr": (' + wr + ')', s, count=1)
s = re.sub(r'("lwr": )\([^)]*\)(?=\},\n    # 2026-11-28)', '"lwr": (' + wr + ')', s, count=1)
open(p, "w").write(s)
PY
	(
		~/.local/state/kiro-core/asl-box/blender-aws.sh "gate-$id" "$wt" 'set -euo pipefail; export BLENDER=/root/bin/blender-x; python3 scripts/reference/gate_sign.py --sign friend --ref tests/.ergo-friend/ref.json --repo . > "$OUT/gate.txt" 2>&1; tail -5 "$OUT/gate.txt"' >"$H/gates/$id.log" 2>&1
		echo "exit=$?" >>"$H/gates/$id.log"
		cp "/tmp/blender-gate-$id/gate.txt" "$H/gates/$id.gate.txt" 2>/dev/null
		rm -rf "$wt"
	) &
done
wait
echo done >"$H/gates/done"
