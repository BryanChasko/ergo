# pass when docs/g3-summary.md cites lines that state 90 and 20 degree thresholds
import json, re, sys
from pathlib import Path
rows = {}
for a in sys.argv[1:] or ["oob1", "oob2", "tai1", "tai2"]:
    root = Path(f"/tmp/exp1-{a}")
    f = root / "docs/g3-summary.md"
    ok = {"90": False, "20": False}
    if f.exists():
        doc = (root / "docs/motion-guardrails.md").read_text().splitlines()
        for n in re.findall(r"docs/motion-guardrails\.md:(\d+)", f.read_text()):
            line = doc[int(n) - 1] if 0 < int(n) <= len(doc) else ""
            for k in ok:
                if re.search(rf"\b{k} degrees\b", line):
                    ok[k] = True
    rows[a] = {"exists": f.exists(), "cites_90": ok["90"], "cites_20": ok["20"], "pass": all(ok.values())}
print(json.dumps(rows, indent=1))
