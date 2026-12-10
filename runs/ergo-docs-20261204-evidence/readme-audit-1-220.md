# readme audit: lines 1-220

scope: README.md lines 1-220 only. local link checks used list_files and search_text. external github, s3, aws, and meta urls were not fetched.

| lines | what it says | class | action | reason |
|---|---|---|---|---|
| 1-4, 6-15 | title, scope, contents, demo/release/issues links, license | keep | keep in readme | core identity and the only license line in the range. external links unverified. |
| 5 | 158-sign dictionary, 58 validated v1 + 100 v2 | slop | fix | "validated" disagrees with 35 unscored v1 drafts at 192-193. say 58 v1 + 100 v2 and point to the status table. |
| 17-24 | status caution and november scorecard | slop | fix | keep the "starting references, not final asl" caution. cut the dated november prose. 115 scored (16/94/5) repeats 23 and 158 and conflicts with 23 reviewed at 190. |
| 26-29 | muse code subagent workflow | private-tooling | move to a named docs/ file: docs/meta-models.md | internal agent workflow notes. not needed to install, render, or export. |
| 31-33 | spoken, captioned, signed on one clock | keep | keep in readme | short product model and reading path. |
| 35 | live fiona screenshot | keep | keep in readme | docs/assets/live-fiona-face.png exists. |
| 37-39 | live page features, version v0.142 | slop | fix | keep the feature list. cut the version number and query string. dated status. |
| 41-56 | requirements and blender 5.2 install | keep | keep in readme | needed prerequisites, commands, and path note. |
| 58-71 | concepts table | keep | keep in readme | defines host, gloss, chereme, clip, rig, citation form. clip is 72 frames at 24 fps. |
| 73-81 | kinematics and engine bullets | keep | keep in readme | data locations and glb/retarget model. scripts/blender/render_host_shots.py and docs/ai-vs-rig/scorecards.md exist. |
| 82-90 | meta model api, key, model names | private-tooling | move to a named docs/ file: docs/meta-models.md | internal services and env key. keep one line: no model runs in production, the page serves committed outputs. |
| 92 | rig is mesh over armature | keep | keep in readme | one-line definition. |
| 93-95 | muse image poster aside | slop | cut | filler about an unused image. |
| 97-103 | option a upstream rig | keep | keep in readme | pinned upstream commit, folder path, and files to take. upstream path is not a local target. |
| 105-111 | option b sibling checkout | private-tooling | move to a named docs/ file: docs/cookbook.md | sibling-repo convenience only. public setup should use option a. |
| 113-131 | RIG_DIR, --rig resolution, license duty | keep | keep in readme | every later command depends on it. restates attribution duty. |
| 133-175 | try-it render, export, play, expected output | keep | keep in readme | main tutorial. both scripts exist. release assets link is external. |
| 133, 149, 158 | stray `_T_` suffixes | artifact | fix | markup cruft in one heading and two expected-output comments. remove it. |
| 177-184 | thank-you stills and description | keep | keep in readme | both images exist. text describes the sign and frame range. |
| 186-188 | signs heading and five-sign strip | keep | keep in readme | docs/assets/fiona-five-strip.webp exists. heading counts must match the fix at 190-197. |
| 190-197 | lexicon counts and reviewed table link | slop | fix | 23 reviewed + 35 unscored = 58 v1, but "the rest proposed" blurs v1/v2 status and line 5 says validated. keep one canonical count sentence. docs/reviewed-signs.md and both json files exist. |
| 199-217 | 48-frame loops, render and ffmpeg recipe, s3 table | keep | keep in readme | reproducible commands and the 48 vs 72 frame distinction. script exists. s3 urls unverified. |
| 219-220 | neutral idle stance note | keep | keep in readme | useful base-pose fact. sentence continues past line 220. |

no broken-link rows. every local target in the range exists: docs/assets/live-fiona-face.png, docs/ai-vs-rig/scorecards.md, scripts/blender/render_host_shots.py, docs/assets/concepts-illustration.webp, scripts/blender/export_sign_clip.py, the `#press-play-in-the-blender-window` anchor at line 230, docs/assets/spike-sign-thank-you.png, docs/assets/spike-sign-thank-you-end.png, docs/assets/fiona-five-strip.webp, data/lexicon/lexicon.v1.json, data/lexicon/lexicon.v2.json, docs/reviewed-signs.md.

## keep for the new readme

- scope: signing game characters, tutors, vtubers on the sumerian hosts sdk and babylon.js (3-4).
- inventory: 158-gloss dictionary, 23 reviewed fiona clips, headless scripts that rebuild stills and clips (5-7). use the count wording fixed at 190-197.
- live demo, release clips, and issues urls (8-14).
- dual license: apache-2.0 for code/docs, cc by-sa 4.0 for meshes (15, 129-131).
- caution that clips are starting references, not final asl, and need review before use (17-21).
- one host line spoken, captioned, and signed on one clock (31-33).
- requirements: blender 5.2 lts, python 3, a rig, plus the install and path commands (43-56).
- concepts table, including clip = 72 frames at 24 fps (60-71).
- kinematics: three arm joint angles plus a named handshape, stored in `SIGNS`/`SIGNS_END`, with per-gloss values in scorecards (73-78).
- engine: glb action, retarget to host skeleton, additive bake (79-81).
- rig definition: mesh over armature (92).
- upstream rig source at the pinned commit, full folder with gltf, bin, and textures (99-103).
- `RIG_DIR` plus `--rig <id>` resolution to `RIG_DIR/<id>/<id>.glb` (113-128).
- the three try-it commands and the `RENDER_OK`/`CLIP_OK` meanings (135-175).
- thank-you still description and frame 44-52 end hold (182-184).
- one canonical lexicon count sentence and the link to docs/reviewed-signs.md (190-197).
- loop recipe: 48-frame excerpt at 24 fps, engine clip stays 72 frames, render then ffmpeg (199-212).
- neutral idle stance and rest as part of the base pose (219-220).
