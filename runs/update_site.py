from __future__ import annotations

"""Apply Ergo-produced sign clips and layout-derived gesture timings to the site worktree.

Usage: python3 runs/update_site.py [question-worktree]
"""

import importlib.util
import json
import os
import shutil
import sys
from pathlib import Path

SITE = Path("~/code/chasko-labs/bace-wt-ergo-hello-friend")
SIGNS_FINAL = Path("~/code/chasko-labs/signs-wt-ergo-final")

GLB_SOURCES = {
    "hello": Path("~/code/chasko-labs/signs-wt-ergo-hello-r4/.ergo/export/sign-hello.glb"),
    "friend": Path("~/code/chasko-labs/signs-wt-ergo-friend-r4/.ergo/export/sign-friend.glb"),
    "thank-you": Path("~/code/chasko-labs/signs-wt-ergo-thank-you-r4/.ergo/export/sign-thank-you.glb"),
    "yes": Path("~/code/chasko-labs/signs-wt-ergo-yes-r4/.ergo/export/sign-yes.glb"),
    "no": Path("~/code/chasko-labs/signs-wt-ergo-no-r4/.ergo/export/sign-no.glb"),
    "goodbye": Path("~/code/chasko-labs/signs-wt-ergo-goodbye-r4/.ergo/export/sign-goodbye.glb"),
}


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def frame(value: float):
    scaled = value * 2.5
    return int(scaled) if float(scaled).is_integer() else scaled


def queue_entry(layout: dict[str, int]) -> dict:
    start = frame(layout["start"])
    start_hold = frame(layout["start_hold"])
    rest = frame(layout["rest"])
    return {
        "queueOptions": [
            {"name": "in", "from": 1, "to": start, "loopCount": 1},
            {"name": "hold", "from": start, "to": start_hold},
            {"name": "out", "from": start_hold, "to": rest, "loopCount": 1},
        ],
        "base": "idle",
    }


def main() -> None:
    question_wt = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if question_wt is None:
        raise SystemExit("pass the passing question worktree")
    glb_sources = dict(GLB_SOURCES)
    glb_sources["question"] = question_wt / ".ergo/export/sign-question-fiona.glb"

    keys_module = load_module("sign_keys_final", SIGNS_FINAL / "scripts/blender/sign_keys.py")
    layouts = {sign: keys_module.layout_for(sign) for sign in glb_sources}

    for host in ("adult_female", "adult_male"):
        fixture_dir = SITE / "fixtures/animations" / host
        gesture_path = fixture_dir / "gesture.json"
        gesture = json.loads(gesture_path.read_text())
        for sign in glb_sources:
            gesture[sign] = queue_entry(layouts[sign])
        gesture_path.write_text(json.dumps(gesture, indent="\t") + "\n")
        for sign, source in glb_sources.items():
            target = fixture_dir / f"sign-{sign}.glb"
            shutil.copyfile(source, target)
            print(f"{host} {sign}: {source} -> {target}")

    print(json.dumps({sign: queue_entry(layout) for sign, layout in layouts.items()}, indent=2))


if __name__ == "__main__":
    main()