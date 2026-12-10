# asset provenance audit

scope: text-only review of image paths under docs and assets. host identities come from README.md:99-110. host-only means no third-party person appears; it covers host renders and project-made graphics. third-party-person covers human photos or frames and other third-party person imagery. unknown marks text that does not settle the owner rule.

| path | class | evidence | action |
| --- | --- | --- | --- |
| docs/assets/ref-*.png | third-party-person | cropped documentation mp4 frames from sign-language-mocap-archive, entries under fingerspelling letters and numbers (docs/credits.md:24-31, docs/cookbook.md:68-76). the stills are reference pixels of a complete hand, not host renders (docs/cookbook.md:71-76). mediapipe hand landmarks run on these photo-domain stills (docs/ai-review.md:39-47, docs/cookbook.md:93-96). | remove |
| docs/ai-vs-rig/ai-*.webp | unknown | muse-image-1.0 output from the prompt "photorealistic adult woman signing ASL" (docs/ai-vs-rig/prompts.md:3-23). the text documents a synthetic non-host woman, not a sumerian host. | needs eye check |
| docs/ai-vs-rig/fp-*.webp | unknown | muse-image-1.0 output from the prompt "photorealistic american sign language interpreter" (docs/ai-vs-rig/fingerspell.md:3-10). the nine files are listed at docs/ai-vs-rig/fingerspell.md:21-31. | needs eye check |
| docs/ai-vs-rig/edit-*.webp | unknown | edits keep the same generated woman, or turn a rig still into a photorealistic woman (docs/ai-vs-rig/prompts.md:63-80, docs/ai-vs-rig/verdicts.md:45-50). later edits use the same lever (docs/ai-vs-rig/prompts.md:87-115). | needs eye check |
| docs/ai-vs-rig/cmp/cmp-*-ai.webp | unknown | each file is an ai crop of face plus signing hand from the generated set (docs/ai-vs-rig/verdicts.md:27-30). | needs eye check |
| docs/assets/demo-poster.webp | unknown | generated from the prompt "stylized 3D animated woman host signing American Sign Language" and saved at this path (docs/ai-vs-rig/prompts.md:44-53). the figure is not a named sumerian host. | needs eye check |
| docs/ai-vs-rig/cmp/cmp-*-rig.png, docs/ai-vs-rig/cmp/zoom-eight-hand.png | host-only | rig crops come from the citation still, and the zoom is a rig eight hand close-up (docs/ai-vs-rig/verdicts.md:27-31). | keep |
| docs/assets/spike-hand-*.png | host-only | pose_handshapes.py writes spike-hand-{a,b,f,n1,n5}.png and profile variants (scripts/spike-finger-articulation/pose_handshapes.py:13-16). render_host_shots.py writes number-2 through number-9 handshots (scripts/blender/render_host_shots.py:1519-1525). | keep |
| docs/assets/spike-host-*.png | host-only | the shot registry writes full-body, signing-neutral, signing-torso, face-neutral, torso, and cam variants from the host rig (scripts/blender/render_host_shots.py:16-23, scripts/blender/render_host_shots.py:1511-1518). cookbook embeds these host renders (docs/cookbook.md:697, docs/cookbook.md:748, docs/cookbook.md:784, docs/cookbook.md:889). | keep |
| docs/assets/spike-sign-*.png | host-only | the shot registry writes sign stills from the host rig (scripts/blender/render_host_shots.py:1507-1510). reviewed-signs.md embeds them in the fiona column (docs/reviewed-signs.md:37-56). | keep |
| docs/assets/spike-finger-v2.png | host-only | original blender render on the cristine host fixture (scripts/spike-finger-articulation/README.md:10-24, docs/asset-licensing.md:15). | keep |
| docs/assets/posture-transition/*.png | host-only | the posture-transition shot writes this frame directory (scripts/blender/render_host_shots.py:1517-1518). cookbook embeds the front and side host frames (docs/cookbook.md:836-842). | keep |
| docs/assets/sign-thank-you-move/*.png | host-only | cookbook embeds the thank-you move frames (docs/cookbook.md:649-651). the render command uses the fiona rig (assets/README.md:15-29). | keep |
| docs/assets/sign-goodbye-move.webp, docs/assets/sign-help-move.webp | host-only | both loops are rig-rendered sprite proofs (docs/asset-pipeline.md:55-63). | keep |
| docs/assets/cam-hands.png, docs/assets/cam-torso.png | host-only | both views are rig-rendered (docs/asset-pipeline.md:49-54). the shot registry names their output files (scripts/blender/render_host_shots.py:1513-1516). | keep |
| docs/assets/fiona-five-strip.webp | host-only | pillow labels five fiona rig stills in one image (assets/README.md:147-152). readme embeds the same strip (README.md:188). | keep |
| docs/assets/gui-step1-imported.png, docs/assets/gui-step2-posed.png, docs/assets/gui-step3-playing.png | host-only | the blender walkthrough captures the imported fiona rig, its pose, and its action (README.md:262, README.md:270, README.md:282). | keep |
| docs/assets/ui-fiona-viewport.webp, docs/assets/ui-fiona-action.webp | host-only | the ui capture procedure opens the fiona rig in blender (assets/README.md:154-189). readme embeds both captures (README.md:232, README.md:290). | keep |
| docs/assets/live-fiona-face.png | host-only | the live page capture shows a host; alt text names fiona and the caption names jay, both sumerian hosts (README.md:35-39, README.md:99-110). | keep |
| docs/assets/upstream-stand-idle-rest-fiona.png, docs/assets/upstream-rest-arms-down-fiona.png | host-only | both stills are fiona rest poses ported from the upstream asset batch (README.md:219-227). | keep |
| docs/assets/remote-gui-thank-you-frame20.webp | host-only | screen sharing capture of the fiona thank-you scene in blender (docs/remote-blender-from-mac.md:135). | keep |
| docs/site-audit/*.png | host-only | headless chromium captures of the live signing app, with deck, host, quiz, and builder states (docs/interaction-matrix.md:17-20, docs/interaction-matrix.md:53-77). the screenshot rounds assign the same directory to the live-site audit (docs/screenshot-rounds.md:9-13). | keep |
| docs/assets/backdrop-*.webp | host-only | three empty-stage plates with no characters and no text (docs/asset-pipeline.md:64-70). | keep |
| docs/assets/icon-*.webp | host-only | generated flat vector category icons; the set lists all seven files (docs/asset-pipeline.md:18-27, docs/asset-pipeline.md:37-44). | keep |
| docs/assets/caption-skin.webp | host-only | generated empty caption window skin with no text (docs/asset-pipeline.md:45-48). | keep |
| docs/assets/concepts-illustration.webp | host-only | generated gray mannequin with a visible bone skeleton, no text and no human figure (docs/ai-vs-rig/prompts.md:117-124). | keep |

notes: the unknown rows need an owner decision. the text shows synthetic non-host people, not host renders (docs/ai-vs-rig/prompts.md:3-23, docs/ai-vs-rig/fingerspell.md:3-10). an eye check can confirm the pixels match that text. only the owner can decide whether synthetic non-host people fall under the ban.
