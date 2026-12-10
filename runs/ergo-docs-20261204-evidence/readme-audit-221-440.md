# readme audit: lines 221-440

scope: readme.md lines 221-440 only. every local link and path in this range resolves.

| lines | what it says | class | action | reason |
|---|---|---|---|---|
| 221-228 | upstream stills and issue #2 tracking note | slop | move to docs/asset-pipeline.md | opens mid-sentence; issue status and image provenance belong with asset docs; both pngs exist |
| 230-248 | window layout and headless build of out/ui-fiona.blend | keep | keep in readme | the script and viewport image exist; the command is reproducible |
| 230, 247, 301, 365, 375 | stray _t_ suffixes in headings and comments | artifact | fix | capital t in source; leaked markup, remove all five |
| 250-253 | rig path placeholder and rig_dir default | keep | keep in readme | explains the fixture default and --rig fiona |
| 255-291 | seven gui steps from import to wrist tweak | keep | keep in readme | four referenced images exist; the steps are concrete |
| 292-295 | why the viewport and render differ | slop | move to docs/architecture.md | gesture-queue base is internal engine detail; one clause would do in readme |
| 297-299 | action definition and headless/gui equivalence | slop | move to docs/cookbook.md | the definition is useful; the equivalence repeats 234-248 |
| 301-318 | four parts of a sign and cookbook pointer | keep | keep in readme | core vocabulary; the handshape script and cookbook exist |
| 320-326 | authoring prerequisites and output directory | keep | keep in readme | versions, rig_dir, --rig, and repo-root rule in one place |
| 328-345 | gloss example, two validators, schema pointer | keep | keep in readme | example json, both scripts, and docs/gloss-schema.md exist |
| 347-350 | 58 glosses, 23 reviewed, 35 unscored drafts | slop | cut | dated status counts; docs/reviewed-signs.md is the live table |
| 350-354 | edit pose tables, then drop the draft tag | keep | keep in readme | this is the authoring action; the table file exists |
| 356-376 | render a still and export the 72-frame clip | keep | keep in readme | both scripts exist; expected output is shown |
| 378-381 | watch the clip in the action editor | slop | cut | repeats 272-285 almost step for step |
| 383-388 | review gate before claiming a sign | keep | keep in readme | docs/ai-review.md exists; this is the correctness bar |
| 390-393 | runtime reuses the gesture queue and one clock | keep | keep in readme | states the runtime contract in four lines |
| 395-406, 408-412 | docs route map | keep | keep in readme | every target exists, including docs/decisions/; keep one short line per doc |
| 407 | lexicon v1 is the machine-readable truth | artifact | fix | data/lexicon/lexicon.v2.json exists, so the v1 label is stale |
| 414-420 | built with meta: no model renders a frame | private-tooling | move to docs/meta-models.md | vendor and billing claims, not reader instructions |
| 422-430 | muse model evidence table | private-tooling | move to docs/meta-models.md | model roster, agent notes, and dated pass and queue counts; evidence files exist |
| 432-440 | muse spark gloss demo intro | private-tooling | move to docs/meta-evidence/gloss-draft.md | vendor demo repeats the validator steps at 328-345; continues past 440 |

## keep for the new readme

- line 227: two upstream reference stills are committed under docs/assets/.
- lines 232-248: expected window layout and the headless command that builds out/ui-fiona.blend.
- lines 250-253: the scripts default to the rig_dir fixture; pass --rig fiona for this guide's rig.
- lines 255-262: import fiona.glb through file > import > gltf 2.0; the outliner shows the meshes and one armature.
- lines 264-270: pose mode and a right-wrist rotation reproduce the citation start pose.
- lines 272-285: import the clip, open the action editor, pick thank-you, go to frame 36, and press spacebar for 72 frames.
- lines 286-288: copy tweaked wrist angles into the pose tables and re-run the export.
- lines 303-318: handshape, place, movement, and palm direction combine into a sign; pose values live in the handshape script.
- lines 322-326: blender 5.2 as blender-5.2, python 3, and one rig file are the prerequisites; run from the repo root and write to out/.
- lines 328-345: the gloss json example, the two validator commands, and the schema pointer.
- lines 347-354: start and end poses live in the pose tables in scripts/blender/render_host_shots.py; drop the draft tag after the still matches.
- lines 356-376: the render-still and export-clip commands with their expected output lines.
- lines 383-388: every clip must pass the review gate in docs/ai-review.md before it is called correct; never improvise a sign.
- lines 390-393: one clip per sign on the same skeleton, queued beside gestures and run on the audio and viseme clock.
- lines 395-412: the docs route map, with all targets present; fix the lexicon entry to point at the current file.
