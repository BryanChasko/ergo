from __future__ import annotations

import json
from pathlib import Path

SIGNS = Path("~/code/chasko-labs/blender-asl-cheremes-signs")
OUT = Path(__file__).parent / "tasks.jsonl"

sign_keys = (SIGNS / "scripts/blender/sign_keys.py").read_text()
test_sign_keys = (SIGNS / "tests/test_sign_keys.py").read_text()
asllvd_map = (SIGNS / "scripts/reference/asllvd_map.py").read_text()

hello_prompt = f"""You are a senior Python engineer working on an ASL Blender authoring repo.
Return one JSON object only, with no markdown, with keys "summary" and "patch".
The patch must be a unified diff that applies with `git apply` from the repo root.

Task: add a hello-specific clip layout and a regression test.
Requirements:
- Add SIGN_LAYOUT["hello"] in scripts/blender/sign_keys.py.
- Preserve the existing hello rise keys at frames 4 and 7.
- Use the ASLLVD Brady token for hello: session ASL_2011_06_14_Brady, scene 29,
  frames 1865-1885 at 60 fps, which is 20 frames or 0.333 seconds.
- Clips run at 24 fps. Choose start, start_hold, end, end_hold, and rest values
  that fit that timing and keep the existing rise keys before the start hold.
- Add a focused test in tests/test_sign_keys.py that asserts layout_for("hello")
  returns your values and that the default layout is unchanged.
- Do not change any other sign, reference data, or generated asset.

Current scripts/blender/sign_keys.py:
```python
{sign_keys}
```

Current tests/test_sign_keys.py:
```python
{test_sign_keys}
```
"""

friend_prompt = f"""You are a senior Python engineer working on an ASL Blender authoring repo.
Return one JSON object only, with no markdown, with keys "summary" and "patch".
The patch must be a unified diff that applies with `git apply` from the repo root.

Task: let the ASLLVD mapper map a new sign before a placeholder clip exists.
Requirements:
- Add an optional --signs argument to scripts/reference/asllvd_map.py. It is a
  comma-separated list of sign names.
- When --signs is provided, map exactly those names even if no sign-*.glb exists.
- Without --signs, preserve the current behavior of deriving names from clips.
- Keep exact matching and aliases unchanged. FRIEND exists as an exact gloss.
- Add tests/test_asllvd_map.py with offline unit tests for build_map. Include a
  FRIEND row and prove exact matching returns its token and handshape labels.
- Do not require pandas, openpyxl, network, or an xlsx file in the new tests.

Current scripts/reference/asllvd_map.py:
```python
{asllvd_map}
```
"""

with OUT.open("w") as handle:
    for task_id, prompt in (("hello-layout", hello_prompt), ("friend-map", friend_prompt)):
        handle.write(json.dumps({"id": task_id, "prompt": prompt}) + "\n")
print(OUT)
