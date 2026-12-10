#!/usr/bin/env bash
set -u
here=~/code/bryanchasko/ergo/runs/workflow-20261204-w1
site=~/code/chasko-labs/bace-wt-ergo-hello-friend
fx=$site/fixtures/animations/adult_female/sign-friend.glb
stills=~/code/bryanchasko/ergo/runs/iteration-20261204/friend/stills
for id in cand-t25 cand-t35 cand-t45; do
	out=$here/stage3/$id
	cp "$out/sign-friend.glb" "$fx"
	(cd "$site" && bash scripts/build-sign-demo.sh >/dev/null 2>&1)
	rm -rf "$out/capture2" "$out/sheets2"
	(
		cd "$site" && BASE=http://127.0.0.1:8104/blender-asl-cheremes/ OUT="$out/capture2" HOSTS=fiona,cristine,maya,grace SIGNS=friend VIEWS=front,side PW_MODULE=$site/node_modules/playwright/index.mjs xvfb-run -a node scripts/qa/sign-playback-capture.mjs >"$out/capture2.txt" 2>&1
		echo "capture2_exit=$?" >>"$out/status.txt"
	)
	(
		cd "$site" && python3 scripts/qa/sign-playback-sheet.py --capture "$out/capture2" --stills "$stills" --out "$out/sheets2" >"$out/sheet2.txt" 2>&1
		echo "sheet2_exit=$?" >>"$out/status.txt"
	)
done
cp "$here/sign-friend-site-before.glb" "$fx"
(cd "$site" && bash scripts/build-sign-demo.sh >/dev/null 2>&1)
echo "restore=$?" >"$here/stage3-recapture.done"
