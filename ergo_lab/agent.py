from __future__ import annotations

import argparse
import fcntl
import json
import math
import os
import re
import runpy
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from ergo_lab import bedrock, fleet
from ergo_lab.runlog import redact

TOOL_CONFIG = {
    "tools": [
        {
            "toolSpec": {
                "name": "list_files",
                "description": "List files under a directory in the sign worktree.",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {"path": {"type": "string", "default": "."}},
                    }
                },
            }
        },
        {
            "toolSpec": {
                "name": "read_file",
                "description": "Read a UTF-8 text file in the sign worktree.",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "path": {"type": "string"},
                            "offset": {"type": "integer", "default": 0},
                            "limit": {"type": "integer", "default": 300},
                        },
                        "required": ["path"],
                    }
                },
            }
        },
        {
            "toolSpec": {
                "name": "search_text",
                "description": (
                    "Find a regular expression in worktree text files and return "
                    "path, line number, and matching line."
                ),
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "pattern": {"type": "string"},
                            "path": {"type": "string", "default": "."},
                            "max_results": {"type": "integer", "default": 40},
                        },
                        "required": ["pattern"],
                    }
                },
            }
        },
        {
            "toolSpec": {
                "name": "write_file",
                "description": (
                    "Create a new text file under .ergo, scripts, tests, or data/reference."
                ),
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "path": {"type": "string"},
                            "content": {"type": "string"},
                        },
                        "required": ["path", "content"],
                    }
                },
            }
        },
        {
            "toolSpec": {
                "name": "edit_file",
                "description": "Replace one unique exact text block in a UTF-8 file.",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "path": {"type": "string"},
                            "old": {"type": "string"},
                            "new": {"type": "string"},
                        },
                        "required": ["path", "old", "new"],
                    }
                },
            }
        },
        {
            "toolSpec": {
                "name": "merge_reference_map",
                "description": (
                    "Merge this sign's staged .ergo/reference-map.json entry "
                    "into data/reference/asllvd-map.json."
                ),
                "inputSchema": {"json": {"type": "object", "properties": {}}},
            }
        },
        {
            "toolSpec": {
                "name": "add_sign_row",
                "description": (
                    "Add this sign to SIGNS and SIGNS_END using arm values "
                    "from an existing template sign."
                ),
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "template": {"type": "string"},
                            "hand": {"type": "string"},
                            "left_hand": {"type": "string"},
                        },
                        "required": ["template", "hand"],
                    }
                },
            }
        },
        {
            "toolSpec": {
                "name": "set_layout",
                "description": "Set this sign's five clip frame numbers in sign_keys.py.",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "start": {"type": "integer"},
                            "start_hold": {"type": "integer"},
                            "end": {"type": "integer"},
                            "end_hold": {"type": "integer"},
                            "rest": {"type": "integer"},
                        },
                        "required": ["start", "start_hold", "end", "end_hold", "rest"],
                    }
                },
            }
        },
        {
            "toolSpec": {
                "name": "run_fit",
                "description": (
                    "Run ASLLVD inverse kinematics on the shared Blender GPU "
                    "and save .ergo/fit.json."
                ),
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "host": {"type": "string", "default": "cristine"},
                            "keys": {"type": "string", "default": "auto"},
                            "floor_mm": {"type": "number", "default": 8.0},
                            "solver": {
                                "type": "string",
                                "enum": ["ik", "fit_pose"],
                                "default": "ik",
                            },
                            "side": {
                                "type": "string",
                                "enum": ["r", "l"],
                                "default": "r",
                            },
                        },
                    }
                },
            }
        },
        {
            "toolSpec": {
                "name": "apply_fit",
                "description": (
                    "Apply .ergo/fit.json start, end, and rise keys to the sign source tables."
                ),
                "inputSchema": {"json": {"type": "object", "properties": {}}},
            }
        },
        {
            "toolSpec": {
                "name": "run_tests",
                "description": (
                    "Run the sign repository pytest suite in a network-isolated sandbox."
                ),
                "inputSchema": {"json": {"type": "object", "properties": {}}},
            }
        },
        {
            "toolSpec": {
                "name": "run_checks",
                "description": "Run pytest, lexicon lint, and strict gloss validation.",
                "inputSchema": {"json": {"type": "object", "properties": {}}},
            }
        },
        {
            "toolSpec": {
                "name": "run_gate",
                "description": (
                    "Run the four-host ASLLVD arm-clearance and contact gate on the shared GPU."
                ),
                "inputSchema": {"json": {"type": "object", "properties": {}}},
            }
        },
        {
            "toolSpec": {
                "name": "export_clip",
                "description": "Export this sign's GLB on the shared Blender GPU.",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {"host": {"type": "string", "default": "fiona"}},
                    }
                },
            }
        },
        {
            "toolSpec": {
                "name": "verify_clip",
                "description": (
                    "Verify the exported GLB against the source pose tables on the shared GPU."
                ),
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {"host": {"type": "string", "default": "fiona"}},
                    }
                },
            }
        },
        {
            "toolSpec": {
                "name": "measure_two_hand",
                "description": (
                    "Measure both hands of the exported GLB in the ASLLVD body "
                    "frame and compare wrist spacing, index-tip spacing, and "
                    "left/right mirror error against the staged reference."
                ),
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {"host": {"type": "string", "default": "fiona"}},
                    }
                },
            }
        },
        {
            "toolSpec": {
                "name": "finish",
                "description": (
                    "Finish only after final checks, four-host gate, GLB export, "
                    "and bake verification pass."
                ),
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {"summary": {"type": "string"}},
                        "required": ["summary"],
                    }
                },
            }
        },
    ]
}

TEXT_SUFFIXES = {".json", ".md", ".py", ".txt"}
SAFE_SIGN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SAFE_HOST = re.compile(r"^[a-z]+$")


class ToolFailure(RuntimeError):
    pass


def tail(text: str, limit: int = 12000) -> str:
    return text if len(text) <= limit else text[-limit:]


def read_json(path: Path) -> Any:
    return json.loads(path.read_text())


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(redact(json.dumps(value, indent=2, sort_keys=True) + "\n"))
    temporary.replace(path)


def append_jsonl(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as handle:
        handle.write(redact(json.dumps(value, sort_keys=True)) + "\n")


def safe_path(root: Path, relative: str) -> Path:
    if not relative or relative.startswith(("/", "~")):
        raise ToolFailure("path must be relative to the worktree")
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError as exc:
        raise ToolFailure("path escapes the worktree") from exc
    if ".git" in candidate.parts:
        raise ToolFailure("git internals are not available")
    return candidate


def table_row(src: str, table: str, sign: str) -> str | None:
    table_start = src.find(table + " = {\n")
    if table_start < 0:
        return None
    table_end = src.find("\n}\n", table_start)
    if table_end < 0:
        return None
    match = re.search(rf'^    "{re.escape(sign)}": \{{', src[table_start:table_end], re.M)
    if not match:
        return None
    start = table_start + match.start()
    depth = 0
    for index in range(table_start + match.end() - 1, table_end):
        if src[index] == "{":
            depth += 1
        elif src[index] == "}":
            depth -= 1
            if depth == 0:
                return src[start : index + 1]
    return None


def changed_row(template: str, sign: str, hand: str, left_hand: str | None) -> str:
    row = re.sub(r'^    "[^"]+": \{', f'    "{sign}": {{', template, count=1)
    row = re.sub(r'"hand": "[^"]+"', f'"hand": "{hand}"', row, count=1)
    if left_hand:
        if '"lhand": "' in row:
            row = re.sub(r'"lhand": "[^"]+"', f'"lhand": "{left_hand}"', row, count=1)
        else:
            right = re.search(
                r'"sh": (\([^\n]+?\)),\s*"el": (\([^\n]+?\)),\s*"wr": (\([^\n]+?\))\}',
                row,
            )
            if not right:
                raise ToolFailure("template row has no right-arm tuples")
            row = row[:-1] + (
                f',\n               "lhand": "{left_hand}", '
                f'"lsh": {right.group(1)}, "lel": {right.group(2)}, '
                f'"lwr": {right.group(3)}}}'
            )
    return row


def insert_table_row(src: str, table: str, row: str) -> str:
    marker = table + " = {\n"
    if marker not in src:
        raise ToolFailure(f"table {table} not found")
    row = row.rstrip()
    if not row.endswith(","):
        row += ","
    return src.replace(marker, marker + row + "\n", 1)


class SignTools:
    def __init__(
        self,
        *,
        root: Path,
        sign: str,
        out_dir: Path,
        remote_runner: Path,
        rig_dir: Path,
        state_dir: Path,
        bwrap: Path,
        runner: Callable[..., Any] | None = None,
        require_two_hand: bool = False,
        write_paths: tuple[str, ...] | None = None,
    ):
        self.root = root.resolve()
        self.sign = sign
        self.out_dir = out_dir
        self.remote_runner = remote_runner
        self.rig_dir = rig_dir
        self.state_dir = state_dir
        self.bwrap = bwrap
        self.run = runner or subprocess.run
        self.lock = threading.Lock()
        self.require_two_hand = require_two_hand
        self.write_paths = write_paths
        self.written: set[str] = set()
        self.state: dict[str, Any] = {
            "dirty": True,
            "tests_ok": False,
            "checks_ok": False,
            "gate_ok": False,
            "export": None,
            "exports": {},
            "verify_ok": False,
            "verified_hosts": [],
            "two_hand": None,
            "two_hand_ok": False,
            "finished": False,
        }
        self.remote_input = self.root / "tests" / f".ergo-{sign}"
        self.remote_input.mkdir(parents=True, exist_ok=True)
        staged_ref = self.root / ".ergo" / "ref.json"
        if staged_ref.exists():
            shutil.copyfile(staged_ref, self.remote_input / "ref.json")

    def record(self, record: dict[str, Any]) -> None:
        append_jsonl(self.out_dir / "tools.jsonl", record)

    def command(self, argv: list[str], *, timeout: int = 600) -> dict[str, Any]:
        started = time.monotonic()
        try:
            completed = self.run(
                argv,
                cwd=self.root,
                capture_output=True,
                text=True,
                check=False,
                timeout=timeout,
                env=dict(os.environ, RIG_DIR=str(self.rig_dir)),
            )
        except subprocess.TimeoutExpired as exc:
            return {
                "exit_code": 124,
                "stdout": tail((exc.stdout or "") if isinstance(exc.stdout, str) else ""),
                "stderr": f"timed out after {timeout}s",
                "seconds": round(time.monotonic() - started, 3),
            }
        return {
            "exit_code": completed.returncode,
            "stdout": tail(completed.stdout or ""),
            "stderr": tail(completed.stderr or ""),
            "seconds": round(time.monotonic() - started, 3),
        }

    def invalidate(self) -> None:
        self.state.update(
            dirty=True,
            tests_ok=False,
            checks_ok=False,
            gate_ok=False,
            export=None,
            exports={},
            verify_ok=False,
            verified_hosts=[],
            two_hand=None,
            two_hand_ok=False,
            finished=False,
        )

    def safe_edit_path(self, relative: str) -> Path:
        path = safe_path(self.root, relative)
        if self.write_paths is not None:
            if relative not in self.write_paths:
                raise ToolFailure(f"writes are limited to {list(self.write_paths)}")
            return path
        allowed = (
            relative.startswith(".ergo/")
            or relative.startswith("scripts/")
            or relative.startswith("tests/")
            or relative.startswith("data/reference/")
        )
        if not allowed or path.suffix not in TEXT_SUFFIXES:
            raise ToolFailure(
                "writes are limited to .ergo, scripts, tests, and data/reference text"
            )
        return path

    def list_files(self, path: str = ".") -> str:
        target = safe_path(self.root, path)
        if not target.is_dir():
            raise ToolFailure("not a directory")
        names = []
        for child in sorted(target.rglob("*")):
            if ".git" in child.parts:
                continue
            if child.is_file():
                names.append(str(child.relative_to(self.root)))
            if len(names) >= 400:
                names.append("... truncated")
                break
        return "\n".join(names)

    def read_file(self, path: str, offset: int = 0, limit: int = 300) -> str:
        target = safe_path(self.root, path)
        if target.suffix not in TEXT_SUFFIXES:
            raise ToolFailure("only text source files can be read")
        lines = target.read_text().splitlines()
        offset = max(0, int(offset))
        limit = min(max(1, int(limit)), 500)
        selected = lines[offset : offset + limit]
        return "\n".join(f"{number + 1}: {line}" for number, line in enumerate(selected, offset))

    def search_text(self, pattern: str, path: str = ".", max_results: int = 40) -> str:
        if not pattern or len(pattern) > 200:
            raise ToolFailure("pattern must be 1 to 200 characters")
        try:
            regex = re.compile(pattern)
        except re.error as exc:
            raise ToolFailure(f"invalid regular expression: {exc}") from exc
        target = safe_path(self.root, path)
        files = [target] if target.is_file() else sorted(target.rglob("*"))
        matches = []
        for candidate in files:
            if not candidate.is_file() or ".git" in candidate.parts:
                continue
            if candidate.suffix not in TEXT_SUFFIXES:
                continue
            try:
                lines = candidate.read_text().splitlines()
            except UnicodeDecodeError:
                continue
            for number, line in enumerate(lines, 1):
                if regex.search(line):
                    relative = candidate.relative_to(self.root)
                    matches.append(f"{relative}:{number}: {line[:500]}")
                    if len(matches) >= min(max(1, int(max_results)), 100):
                        return "\n".join(matches)
        return "\n".join(matches) if matches else "no matches"

    def write_file(self, path: str, content: str) -> str:
        target = self.safe_edit_path(path)
        if target.exists():
            raise ToolFailure("file exists; use edit_file for a targeted change")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
        self.invalidate()
        self.written.add(path)
        return f"created {path} ({len(content)} bytes)"

    def edit_file(self, path: str, old: str, new: str) -> str:
        target = self.safe_edit_path(path)
        src = target.read_text()
        count = src.count(old)
        if count != 1:
            raise ToolFailure(f"old text must occur exactly once, found {count}")
        target.write_text(src.replace(old, new, 1))
        self.invalidate()
        self.written.add(path)
        return f"edited {path}"

    def merge_reference_map(self) -> str:
        source = self.root / ".ergo" / "reference-map.json"
        target = self.root / "data" / "reference" / "asllvd-map.json"
        incoming = read_json(source)
        document = read_json(target)
        entry = incoming["signs"][self.sign]
        if not entry.get("tokens"):
            raise ToolFailure("reference map has no tokens for this sign")
        document["signs"][self.sign] = entry
        write_json(target, document)
        self.invalidate()
        return f"merged {self.sign}: {len(entry['tokens'])} tokens"

    def add_sign_row(self, template: str, hand: str, left_hand: str | None = None) -> str:
        if not SAFE_SIGN.fullmatch(template):
            raise ToolFailure("unsafe template sign")
        path = self.root / "scripts" / "blender" / "render_host_shots.py"
        src = path.read_text()
        if table_row(src, "SIGNS", self.sign):
            raise ToolFailure("sign already exists in SIGNS")
        start = table_row(src, "SIGNS", template)
        end = table_row(src, "SIGNS_END", template)
        if not start or not end:
            raise ToolFailure("template sign is missing from a table")
        src = insert_table_row(src, "SIGNS", changed_row(start, self.sign, hand, left_hand))
        src = insert_table_row(src, "SIGNS_END", changed_row(end, self.sign, hand, left_hand))
        path.write_text(src)
        self.invalidate()
        return f"added {self.sign} start/end rows from {template} with hand {hand}"

    def set_layout(self, **layout: int) -> str:
        names = ("start", "start_hold", "end", "end_hold", "rest")
        values = [int(layout[name]) for name in names]
        if values != sorted(set(values)) or values[0] <= 1:
            raise ToolFailure("layout frames must be strictly increasing and start after frame 1")
        path = self.root / "scripts" / "blender" / "sign_keys.py"
        src = path.read_text()
        entry = (
            f'    "{self.sign}": {{'
            + ", ".join(f'"{name}": {value}' for name, value in zip(names, values, strict=True))
            + "},\n"
        )
        existing = re.search(rf'^    "{re.escape(self.sign)}": \{{', src, re.M)
        if existing:
            depth = 0
            end = None
            for index in range(existing.end() - 1, len(src)):
                if src[index] == "{":
                    depth += 1
                elif src[index] == "}":
                    depth -= 1
                    if depth == 0:
                        end = index + 1
                        break
            if end is None:
                raise ToolFailure("unbalanced SIGN_LAYOUT entry")
            while end < len(src) and src[end] in ", \t":
                end += 1
            if end < len(src) and src[end] == "\n":
                end += 1
            src = src[: existing.start()] + entry + src[end:]
        else:
            marker = "SIGN_LAYOUT = {\n"
            if marker not in src:
                raise ToolFailure("SIGN_LAYOUT not found")
            src = src.replace(marker, marker + entry, 1)
        path.write_text(src)
        self.invalidate()
        return f"layout {self.sign}: {dict(zip(names, values, strict=True))}"

    def remote(self, action: str, command: str, output_name: str | None = None) -> dict[str, Any]:
        tag = f"ergo-agent-{self.sign}-{action}-{int(time.time() * 1000)}"
        argv = [str(self.remote_runner), tag, str(self.root), command]
        self.state_dir.mkdir(parents=True, exist_ok=True)
        lock_path = self.state_dir / "locks" / "blender-gpu.lock"
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        with lock_path.open("w") as lock_handle:
            fcntl.flock(lock_handle, fcntl.LOCK_EX)
            result = self.command(argv, timeout=3700)
            fcntl.flock(lock_handle, fcntl.LOCK_UN)
        if output_name and result["exit_code"] == 0:
            source = Path("/tmp") / f"blender-{tag}" / output_name
            if not source.exists():
                result["exit_code"] = 1
                result["stderr"] += f"\nmissing remote output {source}"
            else:
                target = self.root / ".ergo" / output_name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
                result["artifact"] = str(target.relative_to(self.root))
        result["command"] = command
        return result

    def run_fit(
        self,
        host: str = "cristine",
        keys: str = "auto",
        floor_mm: float = 8.0,
        solver: str = "ik",
        side: str = "r",
    ) -> dict[str, Any]:
        if not SAFE_HOST.fullmatch(host) or not re.fullmatch(r"auto|[0-9.,]*", keys):
            raise ToolFailure("unsafe fit argument")
        if not 0.0 < float(floor_mm) <= 30.0:
            raise ToolFailure("floor_mm must be between 0 and 30")
        if solver not in {"ik", "fit_pose"}:
            raise ToolFailure("unknown solver")
        if side not in {"r", "l"}:
            raise ToolFailure("unknown side")
        ref = self.remote_input / "ref.json"
        if not ref.exists():
            raise ToolFailure("no staged .ergo/ref.json")
        script = {
            ("ik", "r"): "ik_pose.py",
            ("ik", "l"): "ik_pose_left.py",
            ("fit_pose", "r"): "fit_pose.py",
            ("fit_pose", "l"): "fit_pose_left.py",
        }[(solver, side)]
        if solver == "fit_pose":
            command = (
                "set -e\n"
                f"/root/blender-run.sh -P scripts/reference/{script} -- "
                f"--host {host} --sign {self.sign} "
                f"--ref tests/.ergo-{self.sign}/ref.json "
                f'--out "$OUT/fit.json" --keys "{keys or ""}" '
                "--path-hosts fiona,cristine,maya,grace\n"
            )
        else:
            command = (
                "set -e\n"
                f"/root/blender-run.sh -P scripts/reference/{script} -- --host {host} "
                f"--sign {self.sign} --ref tests/.ergo-{self.sign}/ref.json "
                f'--out "$OUT/fit.json" --keys "{keys or ""}" '
                f"--path-hosts fiona,cristine,maya,grace --floor-mm {float(floor_mm)}\n"
            )
        result = self.remote("fit", command, "fit.json")
        if result["exit_code"] == 0:
            fit = read_json(self.root / ".ergo" / "fit.json")
            result["fit"] = {
                key: fit.get(key)
                for key in ("side", "start", "end", "keys", "residual", "clear_mm", "contact_mm")
            }
        return result

    def apply_fit(self) -> str:
        fit = self.root / ".ergo" / "fit.json"
        if not fit.exists():
            raise ToolFailure("run_fit must create .ergo/fit.json first")
        result = self.command(
            ["python3", "scripts/reference/apply_fit.py", "--fit", ".ergo/fit.json"]
        )
        if result["exit_code"] != 0:
            raise ToolFailure(json.dumps(result))
        self.invalidate()
        return result["stdout"]

    def run_tests(self) -> dict[str, Any]:
        result = self.command(
            [
                str(self.bwrap),
                "--ro-bind",
                "/",
                "/",
                "--bind",
                str(self.root),
                str(self.root),
                "--dev-bind",
                "/dev",
                "/dev",
                "--proc",
                "/proc",
                "--unshare-net",
                "--chdir",
                str(self.root),
                "python3",
                "-m",
                "pytest",
                "tests",
                "-q",
            ]
        )
        self.state["tests_ok"] = result["exit_code"] == 0
        if self.state["tests_ok"]:
            self.state["dirty"] = False
        return result

    def run_checks(self) -> dict[str, Any]:
        commands = [
            ["python3", "-m", "pytest", "tests", "-q"],
            ["python3", "scripts/lint_lexicon.py"],
            ["python3", "scripts/validate_gloss.py", "--strict"],
        ]
        results = []
        for argv in commands:
            result = self.command(argv)
            results.append({"argv": argv, **result})
            if result["exit_code"] != 0:
                break
        self.state["checks_ok"] = len(results) == len(commands) and all(
            result["exit_code"] == 0 for result in results
        )
        if self.state["checks_ok"]:
            self.state["dirty"] = False
            self.state["tests_ok"] = True
        return {"commands": results}

    def run_gate(self) -> dict[str, Any]:
        command = (
            "set -euo pipefail\n"
            "export BLENDER=/root/bin/blender-x\n"
            f"python3 scripts/reference/gate_sign.py --sign {self.sign} "
            f'--ref tests/.ergo-{self.sign}/ref.json --repo . | tee "$OUT/gate.txt"\n'
        )
        result = self.remote("gate", command, "gate.txt")
        self.state["gate_ok"] = result["exit_code"] == 0
        return result

    def export_clip(self, host: str = "fiona") -> dict[str, Any]:
        if not SAFE_HOST.fullmatch(host):
            raise ToolFailure("unsafe host")
        output = f"sign-{self.sign}-{host}.glb"
        command = (
            "set -e\n"
            f"/root/blender-run.sh -P scripts/blender/export_sign_clip.py -- "
            f'--sign {self.sign} --host {host} --out "$OUT/{output}"\n'
        )
        result = self.remote("export", command, output)
        if result["exit_code"] == 0:
            export_dir = self.root / ".ergo" / "export"
            export_dir.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.root / ".ergo" / output, export_dir / output)
            shutil.copyfile(export_dir / output, self.remote_input / output)
            self.state["export"] = f".ergo/export/{output}"
            self.state["exports"][host] = self.state["export"]
            self.state["verify_ok"] = False
        return result

    def verify_clip(self, host: str = "fiona") -> dict[str, Any]:
        if not SAFE_HOST.fullmatch(host):
            raise ToolFailure("host must be a lowercase host name")
        output = f"sign-{self.sign}-{host}.glb"
        if not (self.root / ".ergo" / "export" / output).exists():
            raise ToolFailure(f"export_clip for host {host} must succeed first")
        command = (
            "set -euo pipefail\n"
            f"HOST_NAME={host} ANIM_DIR=/root/site/fixtures/animations/adult_female "
            "/root/blender-run.sh -P scripts/qa/verify_sign_clip_bake.py -- "
            f"--clip tests/.ergo-{self.sign}/{output} --sign {self.sign} --host {host} "
            '| tee "$OUT/bake.txt"\n'
        )
        result = self.remote("verify", command, "bake.txt")
        self.state["verify_ok"] = result["exit_code"] == 0
        if self.state["verify_ok"] and host not in self.state["verified_hosts"]:
            self.state["verified_hosts"].append(host)
        return result

    def measure_two_hand(self, host: str = "fiona") -> dict[str, Any]:
        if not SAFE_HOST.fullmatch(host):
            raise ToolFailure("unsafe host")
        output = f"sign-{self.sign}-{host}.glb"
        if not (self.root / ".ergo" / "export" / output).exists():
            raise ToolFailure(f"export_clip for host {host} must succeed first")
        namespace = runpy.run_path(str(self.root / "scripts" / "blender" / "sign_keys.py"))
        layout = namespace["layout_for"](self.sign)
        frames = f"{layout['start']},{layout['end']}"
        command = (
            "set -e\n"
            "/root/blender-run.sh -P scripts/qa/two_hand_metrics.py -- "
            f'--clip tests/.ergo-{self.sign}/{output} --frames "{frames}"\n'
        )
        result = self.remote("two-hand", command, "two-hand.json")
        if result["exit_code"] != 0:
            return result
        clip = read_json(self.root / ".ergo" / "two-hand.json")
        ref = read_json(self.remote_input / "ref.json")
        by_frame = {row["frame"]: row for row in clip["frames"]}
        report: dict[str, Any] = {}
        ok = True
        for phase, frame in (("start", layout["start"]), ("end", layout["end"])):
            joints = ref[phase]["joints"]
            measured = by_frame[frame]
            wrist_ref = math.dist(joints["l_wrist"], joints["r_wrist"])
            index_ref = math.dist(joints["l_index_tip"], joints["r_index_tip"])
            mirror_ref = max(
                abs(joints["l_wrist"][0] + joints["r_wrist"][0]),
                abs(joints["l_wrist"][1] - joints["r_wrist"][1]),
                abs(joints["l_wrist"][2] - joints["r_wrist"][2]),
            )
            mirror_clip = max(
                abs(measured["l_wrist"][0] + measured["r_wrist"][0]),
                abs(measured["l_wrist"][1] - measured["r_wrist"][1]),
                abs(measured["l_wrist"][2] - measured["r_wrist"][2]),
            )
            entry = {
                "frame": frame,
                "wrist_distance": {
                    "reference": round(wrist_ref, 4),
                    "clip": measured["wrist_distance"],
                    "delta": round(measured["wrist_distance"] - wrist_ref, 4),
                },
                "index_tip_distance": {
                    "reference": round(index_ref, 4),
                    "clip": measured["index_tip_distance"],
                    "delta": round(measured["index_tip_distance"] - index_ref, 4),
                },
                "mirror_error": {
                    "reference": round(mirror_ref, 4),
                    "clip": round(mirror_clip, 4),
                },
                "position_error": {
                    side + "_" + joint: round(
                        math.dist(joints[side + "_" + joint], measured[side + "_" + joint]),
                        4,
                    )
                    for side in ("l", "r")
                    for joint in ("wrist", "index_tip")
                },
            }
            entry["ok"] = (
                abs(entry["wrist_distance"]["delta"]) <= 0.05
                and abs(entry["index_tip_distance"]["delta"]) <= 0.05
                and abs(mirror_clip - mirror_ref) <= 0.05
            )
            ok = ok and entry["ok"]
            report[phase] = entry
        self.state["two_hand"] = report
        self.state["two_hand_ok"] = ok
        result["two_hand"] = report
        result["two_hand_ok"] = ok
        return result

    def finish(self, summary: str) -> str:
        if self.write_paths is not None:
            written = [p for p in self.write_paths if p in self.written]
            if not written:
                raise ToolFailure(f"finish requires writing one of {list(self.write_paths)}")
            self.state["finished"] = True
            self.state["summary"] = summary
            return "accepted: docs task output written"
        missing = [
            name
            for name in ("tests_ok", "checks_ok", "gate_ok", "export", "verify_ok")
            if not self.state.get(name)
        ]
        if self.require_two_hand and not self.state.get("two_hand_ok"):
            missing.append("two_hand_ok")
        if self.state["dirty"] or missing:
            raise ToolFailure(
                "finish requires final source edits, run_tests, run_checks, run_gate, "
                f"export_clip, and verify_clip; missing={missing}, dirty={self.state['dirty']}"
            )
        self.state["finished"] = True
        self.state["summary"] = summary
        return "accepted: all final artifacts passed"

    def execute(self, name: str, arguments: dict[str, Any]) -> tuple[str, bool]:
        try:
            if name == "list_files":
                value: Any = self.list_files(arguments.get("path", "."))
            elif name == "read_file":
                value = self.read_file(
                    arguments["path"], arguments.get("offset", 0), arguments.get("limit", 300)
                )
            elif name == "search_text":
                value = self.search_text(
                    arguments["pattern"],
                    arguments.get("path", "."),
                    arguments.get("max_results", 40),
                )
            elif name == "write_file":
                value = self.write_file(arguments["path"], arguments["content"])
            elif name == "edit_file":
                value = self.edit_file(arguments["path"], arguments["old"], arguments["new"])
            elif name == "merge_reference_map":
                value = self.merge_reference_map()
            elif name == "add_sign_row":
                value = self.add_sign_row(
                    arguments["template"], arguments["hand"], arguments.get("left_hand")
                )
            elif name == "set_layout":
                value = self.set_layout(
                    **{
                        key: arguments[key]
                        for key in ("start", "start_hold", "end", "end_hold", "rest")
                    }
                )
            elif name == "run_fit":
                value = self.run_fit(
                    arguments.get("host", "cristine"),
                    arguments.get("keys", "auto"),
                    arguments.get("floor_mm", 8.0),
                    arguments.get("solver", "ik"),
                    arguments.get("side", "r"),
                )
            elif name == "apply_fit":
                value = self.apply_fit()
            elif name == "run_tests":
                value = self.run_tests()
            elif name == "run_checks":
                value = self.run_checks()
            elif name == "run_gate":
                value = self.run_gate()
            elif name == "export_clip":
                value = self.export_clip(arguments.get("host", "fiona"))
            elif name == "verify_clip":
                value = self.verify_clip(arguments.get("host", "fiona"))
            elif name == "measure_two_hand":
                value = self.measure_two_hand(arguments.get("host", "fiona"))
            elif name == "finish":
                value = self.finish(arguments["summary"])
            else:
                raise ToolFailure(f"unknown tool {name}")
            return (value if isinstance(value, str) else json.dumps(value, sort_keys=True)), False
        except Exception as exc:
            return f"{type(exc).__name__}: {exc}", True


DEFAULT_RESUME_NOTE = (
    "The current handshape is n1. If the index-tip spacing is the failing "
    "checkpoint, try X with edit_file and re-measure."
)


DOCS_TOOLS = {"list_files", "read_file", "search_text", "write_file", "edit_file", "finish"}


def docs_tool_config() -> dict[str, Any]:
    return {"tools": [t for t in TOOL_CONFIG["tools"] if t["toolSpec"]["name"] in DOCS_TOOLS]}


def agent_prompt(task: dict[str, Any]) -> str:
    if task.get("mode") == "docs":
        return (
            task["prompt"].rstrip()
            + f"""

You may write only these paths: {", ".join(task["write_paths"])}.
Use search_text to find lines, then read_file around them. Do not page
through whole large files. Call finish when the output file is written.
You have at most {task.get("max_turns", 20)} model turns.
"""
        )
    sign = task["sign"]
    if task.get("mode") == "export":
        host = task.get("export_host", "jay")
        return f"""You are the export verifier for the ASL sign `{sign}`.
The source pose and all solver checks are already complete in this worktree.
Call export_clip with host {host}, then verify_clip with host {host}.
If verification fails, report the error and stop. Do not edit source files.
Call finish with the exact bake evidence. You have at most 6 model turns.
"""
    if task.get("mode") == "fit-pose":
        return f"""You are repairing the four-host clearance gate for `{sign}`.
The inverse-kinematic solver could not clear every host. Use the repository's
alternate coordinate-descent solver, which can trade hand position for
clearance.

Execute this sequence:
1. Call run_fit with host cristine, keys auto, solver fit_pose.
2. Call apply_fit, run_tests, and run_gate.
3. If the gate still fails, call run_fit with host fiona, keys auto,
   solver fit_pose, then repeat apply_fit, run_tests, and run_gate.
4. Call run_checks after the final source edit.
5. Call export_clip and verify_clip with host fiona.
6. Call finish with exact gate and bake evidence.

Do not read source files unless a tool fails. You have at most
{task.get("max_turns", 12)} model turns.
"""
    if task.get("mode") == "clearance":
        floor = float(task.get("floor_mm", 12.0))
        keys = str(task.get("keys", "auto"))
        return f"""You are repairing the four-host clearance gate for `{sign}`.
The prior fit left at least one host below the 8.0 mm floor. The current
source and layout are intentional.

Execute this sequence:
1. Call run_fit with host fiona, keys "{keys}", and floor_mm {floor}.
2. Call apply_fit, run_tests, and run_gate.
3. If the gate still fails, call run_fit with host maya, keys "{keys}", and
   floor_mm {floor}, then repeat apply_fit, run_tests, and run_gate.
4. If the gate still fails, call run_fit with host grace, keys "{keys}", and
   floor_mm {floor}, then repeat apply_fit, run_tests, and run_gate.
5. Call run_checks after the final source edit.
6. Call export_clip and verify_clip with host fiona.
7. Call finish with exact gate and bake evidence.

Do not read source files unless a tool fails. You have at most
{task.get("max_turns", 14)} model turns.
"""
    if task.get("mode") == "repair":
        return f"""You are completing verification for the ASL sign `{sign}`.
A prior Ergo fit is already saved at .ergo/fit.json. The current source layout
is intentional. Do not explore or change the layout.

Execute this exact sequence:
1. Call apply_fit to write the saved fit.
2. Call run_tests and run_gate.
3. If the gate fails, call run_fit with host fiona, then repeat apply_fit,
   run_tests, and run_gate. Never weaken the gate.
4. Call run_checks after the final source edit.
5. Call export_clip and verify_clip with host fiona.
6. Call finish with exact gate and bake evidence.

Do not read source files unless a tool fails. You have at most
{task.get("max_turns", 12)} model turns.
"""
    if task.get("mode") == "solver":
        return f"""You are the final solver and verifier for the ASL sign `{sign}`.
A starting source row and reference map are staged. Your tool calls must produce
the final ASLLVD-solved pose and prove it. Do not merely describe a patch.

Execute this sequence without broad exploration:
1. Read .ergo/summary.json. Use its first token for pace.
2. Call set_layout. Use rise=8, start_hold=12, movement equal to the token's
   24 fps span rounded to a whole frame with a minimum of 4, end_hold = end+4,
   and rest = end_hold+12.
3. Call run_fit with host cristine and keys auto. Read only the compact fit
   summary returned by that tool.
4. Call apply_fit. This writes your solved start, end, and rise keys.
5. Call run_tests and run_gate. If the gate fails, adjust the fit host or keys
   and repeat run_fit, apply_fit, run_tests, and run_gate. Never weaken a gate.
6. Call run_checks after the final source edit.
7. Call export_clip and verify_clip with host fiona.
8. Call finish with the exact final gate and bake evidence.

Do not call list_files, add_sign_row, or merge_reference_map.
Do not read render_host_shots.py, sign_keys.py, ik_pose.py, or fit_pose.py
unless a tool fails. You have at most {task.get("max_turns", 20)} model turns.
The finish tool rejects missing or stale verification.
"""
    if task.get("two_hand") and task.get("resume"):
        return f"""You are resuming the two-handed repair for the ASL sign `{sign}`.
The worktree already has a left-arm fit and the reference handshape. Do not
re-read the solver source or the reference JSON.

Execute this sequence:
1. Call export_clip with host fiona, then measure_two_hand with host fiona.
2. If two_hand_ok is false, adjust only what the measurement implicates:
   hand/lhand if the handshape is wrong, or run_fit side l with the other
   solver, then apply_fit, export_clip, and measure_two_hand again.
   {task.get("resume_note", DEFAULT_RESUME_NOTE)}
   Do not edit sh/el/wr/lsh/lel/lwr numbers by hand; pose changes come
   only from run_fit and apply_fit. Do not read solver source, reference
   JSON, fit.json, or handshape tables.
3. Call run_tests, run_gate, and run_checks after the final source edit.
4. Call export_clip and verify_clip with host fiona, then measure_two_hand again.
5. Call finish only when two_hand_ok is true, with exact gate, bake, and
   two-hand evidence.

You have at most {task.get("max_turns", 20)} model turns.
"""
    if task.get("two_hand"):
        return f"""You are the two-handed solver and verifier for the ASL sign `{sign}`.
The current source has a right-arm fit and a mirrored left arm. The reference
is asymmetric. Your tool calls must produce and verify both arms. Do not merely
describe a patch.

Execute this sequence:
1. Read .ergo/summary.json for the reference handshape labels and token pace.
2. Use search_text to inspect the `{sign}` row in scripts/blender/render_host_shots.py.
   If the row's hand/lhand do not match the reference handshape, use edit_file
   to correct them. Keep the existing layout unless the reference pace requires
   a change.
3. Call run_fit with side l, solver ik, host cristine, keys "". Then apply_fit.
4. Call export_clip with host fiona, then measure_two_hand with host fiona.
5. If two_hand_ok is false, adjust the left fit: retry side l with solver
   fit_pose, or correct the handshape, then apply_fit, export_clip, and
   measure_two_hand again. Do not change the right arm unless run_gate fails.
6. Call run_tests, run_gate, and run_checks after the final source edit.
7. Call export_clip and verify_clip with host fiona, then measure_two_hand again.
8. Call finish only when two_hand_ok is true, with the exact gate, bake, and
   two-hand evidence.

You have at most {task.get("max_turns", 24)} model turns. The finish tool
rejects missing two-hand verification.
"""
    return f"""You are the owner of the ASL sign `{sign}` in an isolated git worktree.
Use the provided tools to make and verify the actual source changes.
Do not merely describe a patch.

Inputs:
- .ergo/summary.json is the compact ASLLVD handshape and token summary.
- .ergo/ref.json is the full lifted reference; do not read it in full.
- .ergo/reference-map.json is the source map entry; do not read it in full.
- scripts/blender/render_host_shots.py has SIGNS and SIGNS_END.
- scripts/blender/sign_keys.py has SIGN_LAYOUT and SIGN_KEYS.
- scripts/reference/ik_pose.py solves arm poses from the reference.

Inspection rules:
- Start with .ergo/summary.json.
- Use search_text for exact rows, for example pattern `"hello": {{`
  in scripts/blender/render_host_shots.py.
- Use read_file only around a line found by search_text. Do not page through
  large tables or JSON files.

Required procedure:
1. Inspect the reference handshape, token timing, and existing sign rows.
   For a missing sign, call merge_reference_map, then add_sign_row with a
   suitable existing template and the reference handshape. For a two-handed
   sign, set left_hand and keep the template's left arm values.
2. Set the clip layout from the reference pace. The reference is 60 fps and
   the clip is 24 fps. Keep rise frames strictly increasing after frame 1.
3. Run run_fit with host cristine and keys auto. Read .ergo/fit.json.
   If the fit reports a bad path or implausibly large residuals, adjust the
   layout or retry with a justified key list before applying it.
4. Call apply_fit to write the solved start, end, and rise keys.
   Inspect the resulting source diff with read_file.
5. Run run_tests and run_gate. If the gate fails, correct the source/layout
   and repeat fit/apply/tests/gate. Never weaken a test or gate.
6. Run run_checks after the final source edit.
7. Call export_clip and verify_clip with host fiona.
8. Call finish with the source changes and exact final gate and bake evidence.

You have at most {task.get("max_turns", 35)} model turns. Work autonomously.
The finish tool rejects missing or stale verification.
"""


def run_agent(
    task: dict[str, Any],
    *,
    out_dir: Path,
    profile: str,
    region: str,
    model: str,
    max_tokens: int,
    budget: fleet.Budget,
    remote_runner: Path,
    rig_dir: Path,
    state_dir: Path,
    bwrap: Path,
    invoke: Callable[..., bedrock.Reply] = bedrock.invoke_messages,
    sleep: Callable[[float], None] = time.sleep,
    attempts: int = 6,
) -> dict[str, Any]:
    task_id = task["id"]
    task_out = out_dir / task_id
    task_out.mkdir(parents=True, exist_ok=True)
    docs_mode = task.get("mode") == "docs"
    tools = SignTools(
        root=Path(task["worktree"]),
        sign=task.get("sign", task_id),
        out_dir=task_out,
        remote_runner=remote_runner,
        rig_dir=rig_dir,
        state_dir=state_dir,
        bwrap=bwrap,
        require_two_hand=bool(task.get("two_hand")),
        write_paths=tuple(task["write_paths"]) if docs_mode else None,
    )
    tool_config = docs_tool_config() if docs_mode else TOOL_CONFIG
    if task.get("initial_state"):
        tools.state.update(task["initial_state"])
    messages: list[dict[str, Any]] = [{"role": "user", "content": [{"text": agent_prompt(task)}]}]
    total_usage = {"inputTokens": 0, "outputTokens": 0, "totalTokens": 0}
    cost = 0.0
    calls = 0
    max_turns = int(task.get("max_turns", 35))
    report: dict[str, Any] = {
        "id": task_id,
        "sign": task.get("sign", task_id),
        "status": "progress",
        "max_tokens_retries": 0,
    }
    blocked_reason: str | None = None

    for turn in range(max_turns):
        budget.check()
        reply: bedrock.Reply | None = None
        last_error: Exception | None = None
        retried_max_tokens = False
        while True:
            for attempt in range(attempts):
                try:
                    reply = invoke(
                        messages,
                        profile=profile,
                        region=region,
                        model=model,
                        max_tokens=max_tokens,
                        tools=tool_config,
                        metadata={"study": "ergo-cheremes-agent", "task": task_id},
                    )
                    break
                except Exception as exc:
                    last_error = exc
                    retryable = bool(getattr(exc, "retryable", True))
                    append_jsonl(
                        task_out / "api.jsonl",
                        {
                            "turn": turn + 1,
                            "attempt": attempt + 1,
                            "status": "error",
                            "error": str(exc),
                            "retryable": retryable,
                        },
                    )
                    if not retryable:
                        raise
                    if attempt < attempts - 1:
                        sleep(min(60.0, 2.0**attempt))
            if reply is None:
                raise RuntimeError(f"{task_id}: no reply after {attempts} attempts: {last_error}")
            budget.add(reply.usage)
            cost += bedrock.cost_usd(reply.usage)
            for key in total_usage:
                total_usage[key] += int(reply.usage.get(key, 0))
            append_jsonl(
                task_out / "api.jsonl",
                {
                    "turn": turn + 1,
                    "status": 200,
                    "usage": reply.usage,
                    "metrics": reply.metrics,
                    "stop_reason": reply.stop_reason,
                    "seconds": reply.seconds,
                    "estimated_cost_usd": bedrock.cost_usd(reply.usage),
                },
            )
            if reply.stop_reason != "max_tokens":
                break
            if max_tokens >= 32768:
                blocked_reason = f"{task_id}: reply hit max_tokens at cap {max_tokens}"
                break
            if retried_max_tokens:
                blocked_reason = f"{task_id}: reply hit max_tokens after one retry"
                break
            retried_max_tokens = True
            max_tokens = min(2 * max_tokens, 32768)
            report["max_tokens_retries"] += 1
            append_jsonl(
                task_out / "api.jsonl",
                {
                    "turn": turn + 1,
                    "event": "max_tokens_retry",
                    "max_tokens": max_tokens,
                },
            )
            messages.append(
                {
                    "role": "user",
                    "content": [
                        {
                            "text": (
                                "your last reply hit the output limit. keep the reply short: "
                                "one tool call, no prose restating files."
                            )
                        }
                    ],
                }
            )
            reply = None
        if blocked_reason is not None:
            break
        messages.append(reply.message or {"role": "assistant", "content": [{"text": reply.text}]})
        tool_uses = [
            block["toolUse"]
            for block in (reply.message or {}).get("content", [])
            if "toolUse" in block
        ]
        if not tool_uses:
            append_jsonl(
                task_out / "transcript.jsonl",
                {"turn": turn + 1, "assistant": reply.text, "stop_reason": reply.stop_reason},
            )
            if tools.state["finished"]:
                break
            messages.append(
                {
                    "role": "user",
                    "content": [
                        {
                            "text": (
                                "Continue with tools. Call finish only after all final checks pass."
                            )
                        }
                    ],
                }
            )
            continue
        results = []
        for tool_use in tool_uses:
            calls += 1
            name = tool_use["name"]
            arguments = tool_use.get("input") or {}
            output, is_error = tools.execute(name, arguments)
            record = {
                "turn": turn + 1,
                "call": calls,
                "tool": name,
                "input": arguments,
                "output": output,
                "is_error": is_error,
            }
            append_jsonl(task_out / "transcript.jsonl", record)
            results.append(
                {
                    "toolResult": {
                        "toolUseId": tool_use["toolUseId"],
                        "content": [{"text": output}],
                        **({"status": "error"} if is_error else {}),
                    }
                }
            )
            if name == "finish" and not is_error:
                report["finish_summary"] = arguments.get("summary", "")
        messages.append({"role": "user", "content": results})
        if tools.state["finished"]:
            break

    report.update(
        {
            "status": "done" if tools.state["finished"] else "blocked",
            "state": tools.state,
            "tool_calls": calls,
            "usage": total_usage,
            "estimated_cost_usd": cost,
            "turns": turn + 1,
        }
    )
    if blocked_reason:
        report["blocked_reason"] = blocked_reason
    write_json(task_out / "report.json", report)
    return report


def load_tasks(path: Path) -> list[dict[str, Any]]:
    tasks = []
    seen = set()
    for line_number, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        task = json.loads(line)
        for field in ("id", "sign", "worktree"):
            if not task.get(field):
                raise ValueError(f"{path}:{line_number}: missing {field}")
        if task.get("mode") == "docs":
            if not task.get("prompt") or not task.get("write_paths"):
                raise ValueError(f"{path}:{line_number}: docs task needs prompt and write_paths")
        if task["id"] in seen:
            raise ValueError(f"{path}:{line_number}: duplicate id {task['id']}")
        if not SAFE_SIGN.fullmatch(task["sign"]):
            raise ValueError(f"{path}:{line_number}: unsafe sign")
        seen.add(task["id"])
        tasks.append(task)
    if not tasks:
        raise ValueError(f"{path}: no tasks")
    return tasks


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--region", required=True)
    parser.add_argument("--model", default=bedrock.DEFAULT_MODEL)
    parser.add_argument("--max-tokens", type=int, default=8192)
    parser.add_argument("--max-total-tokens", type=int, default=1_000_000)
    parser.add_argument(
        "--remote-runner",
        type=Path,
        default=Path.home() / ".local/state/kiro-core/asl-box/blender-aws.sh",
    )
    parser.add_argument(
        "--rig-dir",
        type=Path,
        default=Path.home() / "code/chasko-labs/blender-asl-cheremes/fixtures/hosts",
    )
    parser.add_argument("--state-dir", type=Path, default=Path.home() / ".local/state/kiro-core")
    parser.add_argument("--bwrap", type=Path, default=Path.home() / ".local/bin/bwrap")
    args = parser.parse_args(argv)

    tasks = load_tasks(args.manifest)
    args.out.mkdir(parents=True, exist_ok=True)
    write_json(args.out / "manifest.json", {"tasks": tasks, "model": args.model})
    budget = fleet.Budget(args.max_total_tokens)
    reports = []
    failures = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(
                run_agent,
                task,
                out_dir=args.out,
                profile=args.profile,
                region=args.region,
                model=args.model,
                max_tokens=args.max_tokens,
                budget=budget,
                remote_runner=args.remote_runner,
                rig_dir=args.rig_dir,
                state_dir=args.state_dir,
                bwrap=args.bwrap,
            ): task["id"]
            for task in tasks
        }
        for future in as_completed(futures):
            task_id = futures[future]
            try:
                task_report = future.result()
                reports.append(task_report)
                if task_report.get("blocked_reason"):
                    failures.append(task_report["blocked_reason"])
            except Exception as exc:
                failures.append(f"{task_id}: {exc}")
    ok = (
        not failures
        and len(reports) == len(tasks)
        and all(report["status"] == "done" for report in reports)
    )
    summary = {
        "ok": ok,
        "reports": sorted(reports, key=lambda report: report["id"]),
        "failures": failures,
        "tokens_used": budget.total_tokens,
        "estimated_cost_usd": sum(report.get("estimated_cost_usd", 0) for report in reports),
    }
    write_json(args.out / "summary.json", summary)
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
