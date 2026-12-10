"""scan a public export for secrets, profanity, and private infrastructure.

usage: python3 scripts/check_public.py <export-dir>
exits 0 when no findings are printed, 1 otherwise. source files that hold the
filter patterns and test fixtures are excluded; every exported log and document
is scanned.
"""

from __future__ import annotations

import ipaddress
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ergo_lab.runlog import PROFANITY, SECRETS

EMAIL = re.compile(r"(?<![\\\w])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
ACCOUNT = re.compile(r"(?<![\d.])\d{12}(?!\d)")
INSTANCE = re.compile(r"\bi-[0-9a-f]{8,17}\b")
PRIVATE_HOST = re.compile(r"\b(?:rocm-aibox|rocmaibox|macmini|mac-mini)\b", re.I)
PRIVATE_PROJECT = re.compile(
    r"\b(?:chasko-labs|signs-wt|kiro-core|asllvd|studio galt|sign-language-mocap|brady)\b", re.I
)
TEXT = {".json", ".jsonl", ".log", ".md", ".py", ".sh", ".txt", ".html", ".toml"}


def files(root: Path) -> list[Path]:
    candidates = [root / "README.md", root / "STATUS.md"]
    candidates += sorted((root / "runs").rglob("*")) if (root / "runs").exists() else []
    candidates += sorted((root / "docs").rglob("*")) if (root / "docs").exists() else []
    return [path for path in candidates if path.is_file() and path.suffix in TEXT]


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    findings = []
    for path in files(root):
        text = path.read_text(errors="replace")
        relative = path.relative_to(root)
        for label, pattern in (
            ("profanity", PROFANITY),
            ("email", EMAIL),
            ("account id", ACCOUNT),
            ("instance id", INSTANCE),
            ("private host", PRIVATE_HOST),
            ("private project", PRIVATE_PROJECT),
            *((label, pattern) for label, pattern in SECRETS.items()),
        ):
            for match in pattern.finditer(text):
                if (
                    label == "account id"
                    and "frame" in text[max(0, match.start() - 12) : match.start()].lower()
                ):
                    continue
                if label == "email" and match.group().endswith(("example.com", "example.org")):
                    continue
                findings.append(f"{relative}: {label}: {match.group()[:40]}")
        for match in IPV4.finditer(text):
            address = ipaddress.ip_address(match.group())
            if address.is_global:
                findings.append(f"{relative}: public ipv4: {match.group()}")
        if "/home/" in text or "/Users/" in text:
            findings.append(f"{relative}: unredacted home path")
    for finding in findings:
        print(finding)
    print(json.dumps({"files": len(files(root)), "findings": len(findings)}))
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
