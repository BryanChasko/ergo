| lines | what it says | class | action | reason |
|---|---|---|---|---|
| 441-447 | validator commands and pasted pass counts | artifact | fix | keep the two commands. cut the token, entry, and file counts because they will drift. |
| 449-452 | draft gloss link and validator gate | keep | keep in readme | the local draft exists. the propose-then-validate split is a core rule. |
| 454-459 | plan, delegation, rubric, and verdict links | slop | fix | plan and delegation prose is internal agent notes. keep one verdict evidence link. the local targets exist. |
| 461-465 | shared hosted api key and base url | keep | keep in readme | this setup applies to all hosted demos. keep it in one place. |
| 466-467 | outputs are committed and rerun advice | slop | cut | this is run status, not a lasting project fact. |
| 469-470 | image is the foil and lifeprint is the reference | keep | keep in readme | this states the comparison rule and prevents a reversed reading. |
| 472-475 | chereme failures and sam capacity note | slop | fix | keep the palm and handshape finding. cut the capacity forecast, which repeats at line 560. |
| 477-488 | retry history, api limits, and evidence links | slop | move to docs/ai-vs-rig/verdicts.md | the attempt log belongs with the verdicts. keep a short api-limit summary and the existing prompts and verdicts links in readme. |
| 490-493 | four-result comparison table | keep | keep in readme | it gives a compact result view. all four local images exist. |
| 495-510 | image generation call and fixed output size | artifact | move to docs/ai-vs-rig/prompts.md | the request belongs with the prompt log. the exact label and 1280x1920 note overstate repeatability because size and aspect were not logged. |
| 512-529 | reference-image edit call | keep | move to docs/ai-vs-rig/prompts.md | keep the source conversion and hand-only prompt with the other api calls. the local source image exists. |
| 531-536 | nine-word test setup and outcome tally | keep | fix | the counts agree: two pass, one is unscored, six fail. replace the loaded slop label with neutral wording. |
| 537-540 | why pose references may matter later | slop | cut | this repeats the conditioning point at lines 481-484 and adds a forecast. |
| 541-544 | fingerspelling verdicts link and image grid | keep | keep in readme | the local verdicts file exists. the grid gives compact evidence. the external image url was not fetched. |
| 546-558 | transcribe modes, request, and sample timings | keep | move to docs/meta-evidence/transcribe.md | keep the mode difference in readme. move the request and sample timings to a named evidence file. the local wav exists. |
| 560-571 | sam hand-mask request and 429 forecast | artifact | fix | cut the capacity forecast. move the request to the verdicts evidence. the raw image url names another repo and needs correction. the local image path exists. |
| 573-585 | glimmer host, port, timings, and payload limits | private-tooling | move to docs/local-model-review.md | these are machine-specific run notes. keep them out of the main readme. |
| 586-591 | generic ollama setup and review advice | slop | cut | the install and prompt advice is generic. retain only the human-review rule in the method notes. |
| 593-594 | muse code and muse spark relationship | slop | move to docs/blender-mcp.md | this is a forward reference and repeats demo 8. |
| 596-626 | agent install and local mcp handshake | private-tooling | move to docs/blender-mcp.md | the local agent, port, session, and version output are operator notes. they do not belong in the main readme. |
| 628-650 | tool list and default-scene query | private-tooling | move to docs/blender-mcp.md | keep the probe with the bridge instructions. the cube scene is sample output, not project evidence. |
| 652-656 | switching to fiona's local file | private-tooling | cut | this depends on an unnamed local file and unshown scene state. keep only generic tool capabilities in the bridge doc. |
| 658 | public signing demo link | keep | keep in readme | it is the single demo link for this range. the external target was not fetched. |

## keep for the new readme

- 443, 445: the gloss and lexicon validators are the merge gate.
- 449-452: the draft gloss is linked, and model output must pass the validators.
- 458-459: the sign-off has a committed verdicts file.
- 463-465: hosted demos share one base url and the model_api_key environment variable.
- 469-470: generated images are foils. each result is judged against the lifeprint citation first.
- 472-474: the observed ai failures are chereme errors in palm and handshape, not anatomy errors.
- 481-484: the tested api lacks controlnet-style pose conditioning and video generation. blender supplies motion.
- 486-488: full calls and verdicts have committed evidence files.
- 490-493: the four-result table records the thank-you, hello, and eight outcomes with local images.
- 497-499: the prompt log omits size and aspect, so exact pixels may differ.
- 514-525: the reference edit converts the webp source and limits the requested change to the signing hand.
- 533-536: the fingerspelling test has nine words, two passes, one unscored result, and six failures.
- 542-544: per-word verdicts and the nine-image grid document the fingerspelling test.
- 546: endpointing returns turns. push_to_talk returns none.
- 563-570: the sam request asks for hand masks from a comparison image.
- 591: a human reviewer makes the final decision.
- 658: the public signing demo is linked.