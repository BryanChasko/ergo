this repo is an asl sign dictionary and the pipeline that builds signing hosts: author a sign in blender, export it as a glb action, and play it on a host in babylon.js. it targets game characters, tutors, and vtubers on the amazon sumerian hosts sdk. the two lexicons hold 158 glosses, 58 v1 and 100 v2. 23 v1 signs have reviewed engine clips and the other 35 v1 signs are unscored drafts, tracked in [docs/reviewed-signs.md](docs/reviewed-signs.md). the clips are starting references, not final asl, and need review before use.

![friend playback contact sheet on fiona, cristine, maya and grace](docs/assets/friend-playback-index.png)
*playback frames of the sign friend on the four hosts, captured from the babylon.js demo.*

## how a sign is built

a sign is one chereme, built from four parts:

- handshape: which fingers extend and how the rest fold. the joint angles live in `scripts/spike-finger-articulation/pose_handshapes.py`.
- location: where the sign happens, such as chin, forehead, chest, or mouth.
- movement: the path the hand travels, such as the forward-down arc of thank-you.
- palm orientation: which way the palm faces. presets cover nearly every case.

start and end arm poses live in the pose tables in `scripts/blender/render_host_shots.py`. author in blender, render a still, and compare it with the dictionary citation before exporting.

```bash
# render the citation still
blender-5.2 -b --factory-startup --python-exit-code 1 \
  -P scripts/blender/render_host_shots.py -- \
  --out-dir out --shot sign-thank-you --rig fiona

# export the 72-frame engine clip
blender-5.2 -b --factory-startup --python-exit-code 1 \
  -P scripts/blender/export_sign_clip.py -- \
  --sign thank-you --rig fiona --out out/sign-thank-you-fiona.glb
```

the export is one glb action: bone angles over 72 frames at 24 fps. babylon.js retargets it onto the host skeleton and bakes it additive. at runtime each sign is one clip on that skeleton, queued beside gestures and played on the same clock as speech and visemes. one host line plays spoken, captioned, and signed together.

worked pose examples are in [docs/cookbook.md](docs/cookbook.md). token rules are in [docs/gloss-schema.md](docs/gloss-schema.md). the runtime model is in [docs/architecture.md](docs/architecture.md).

## how a sign is checked

two validators form the merge gate. they check gloss tokens and lexicon entries:

```bash
python3 scripts/validate_gloss.py data/examples/gloss-demo.json
python3 scripts/lint_lexicon.py
```

a model may propose a draft, but the validators dispose. the review gate in [docs/ai-review.md](docs/ai-review.md) sets the bar: a clip must match its dictionary citation before it is called a sign. never improvise a sign or label a generic gesture as one.

reviewers compare playback sheets next to reference stills. generated images are foils, never references. a human reviewer makes the final call. human eye review is acceptance. per-sign verdicts live in [docs/reviewed-signs.md](docs/reviewed-signs.md), and the evidence is in [docs/ai-vs-rig/verdicts.md](docs/ai-vs-rig/verdicts.md). [docs/reviewer-guide.md](docs/reviewer-guide.md) describes the signer path, and [docs/ai-vs-rig/scorecards.md](docs/ai-vs-rig/scorecards.md) holds the per-gloss pose values.

## repository map

- `assets/` - asset notes; large binaries ship as release files, not in git.
- `data/` - lexicon json, gloss examples, and pose envelopes.
- `docs/` - schema, cookbook, review gates, decisions, and committed stills and playback sheets.
- `scripts/` - blender render and export scripts, gloss validators, and qa tools.
- `tests/` - unit tests for the pose metrics.

## built with amazon ergo agents

amazon ergo agents split the build into focused jobs: lexicon entries, blender renders, evidence tables, and review passes. the workflow and its checks are recorded in [docs/ergo-agents.md](docs/ergo-agents.md).

## licensing and credits

code and docs are apache-2.0. rig meshes are cc by-sa 4.0, and the rig license requires attribution when you ship. see [docs/asset-licensing.md](docs/asset-licensing.md) for dataset and asset terms and [docs/credits.md](docs/credits.md) for reference attribution. full terms are in [LICENSE](LICENSE).
