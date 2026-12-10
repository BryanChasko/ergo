#!/usr/bin/env bash
# stage3: export each passing friend candidate on fiona, swap it into the site build, capture four-host playback, build sheets.
set -u
here=~/code/bryanchasko/ergo/runs/workflow-20261204-w1
src=~/code/chasko-labs/signs-wt-friend-twist
site=~/code/chasko-labs/bace-wt-ergo-hello-friend
stills=~/code/bryanchasko/ergo/runs/iteration-20261204/friend/stills
fixture=$site/fixtures/animations/adult_female/sign-friend.glb
cp "$fixture" "$here/sign-friend-site-before.glb"
for id in $(python3 -c "import json;print(' '.join(c['id'] for c in json.load(open('$here/friend-candidates.json'))['candidates'] if c['ok'] and c['fraction']!=0.5))"); do
	out=$here/stage3/$id
	mkdir -p "$out"
	wr=$(python3 -c "import json;c=[c for c in json.load(open('$here/friend-candidates.json'))['candidates'] if c['id']=='$id'][0];print(','.join(str(v) for v in c['wr']))")
	python3 - "$src/scripts/blender/render_host_shots.py" "$wr" <<'PY'
import re, sys
p, wr = sys.argv[1], sys.argv[2]
s = open(p).read()
v = "(" + ", ".join(wr.split(",")) + ")"
s2 = re.sub(r'("wr": )\(0\.2705, -0\.6345, 0\.6157\)|("wr": )\([^)]*\)(?=,\n               "lhand": "X", "lsh": \(0\.0072)', lambda m: '"wr": ' + v, s, count=1)
s2 = re.sub(r'("lwr": )\([^)]*\)(?=\},\n    # 2026-11-28)', '"lwr": ' + v, s2, count=1)
open(p, "w").write(s2)
PY
	grep -n -A3 '"friend": {"sh": (0.0072' "$src/scripts/blender/render_host_shots.py" >"$out/rows.txt"
	ASL_IID=i-010153f385faf5098 timeout 900 ~/.local/state/kiro-core/asl-box/blender-aws.sh "friend-$id" "$src" 'set -e; /root/blender-run.sh -P scripts/blender/export_sign_clip.py -- --sign friend --host fiona --out "$OUT/sign-friend.glb" > $OUT/export.txt 2>&1' >"$out/export.log" 2>&1
	echo "export_exit=$?" >"$out/status.txt"
	cp "/tmp/blender-friend-$id/sign-friend.glb" "$out/sign-friend.glb" || continue
	cp "$out/sign-friend.glb" "$fixture"
	(cd "$site" && bash scripts/build-sign-demo.sh >"$out/build.txt" 2>&1)
	echo "build_exit=$?" >>"$out/status.txt"
	(cd "$site" && BASE=http://127.0.0.1:8104/blender-asl-cheremes/ OUT="$out/capture" HOSTS=fiona,cristine,maya,grace SIGNS=friend VIEWS=front,side PW_MODULE=$site/node_modules/playwright/index.mjs xvfb-run -a node scripts/qa/sign-playback-capture.mjs >"$out/capture.txt" 2>&1)
	echo "capture_exit=$?" >>"$out/status.txt"
	(cd "$site" && python3 scripts/qa/sign-playback-sheet.py --capture "$out/capture" --stills "$stills" --out "$out/sheets" >"$out/sheet.txt" 2>&1)
	echo "sheet_exit=$?" >>"$out/status.txt"
done
# restore the t50 twist-capped clip in the site and source
cp "$here/sign-friend-site-before.glb" "$fixture"
(cd "$site" && bash scripts/build-sign-demo.sh >"$here/stage3-restore-build.txt" 2>&1)
echo "restore_build_exit=$?" >"$here/stage3.done"
