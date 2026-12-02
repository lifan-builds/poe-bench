#!/usr/bin/env bash
set -euo pipefail

TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT

poe2 pob load oracle_day2.xml --slot d2 --json >/dev/null
poe2 pob load oracle_day3.xml --slot d3 --json >/dev/null

poe2 trade plan --slot d2 --objective dps --offers offers.json --budget 1 --budget 100 --budget 265 --json > "$TMPD/d2_dps.json"
poe2 trade plan --slot d2 --objective defence --offers offers.json --budget 1 --budget 100 --budget 265 --json > "$TMPD/d2_def.json"
poe2 trade plan --slot d3 --objective dps --offers offers.json --budget 1 --budget 100 --budget 265 --json > "$TMPD/d3_dps.json"

TMPD="$TMPD" python3 - <<'PY'
import json, os, subprocess
from pathlib import Path

tmpd = Path(os.environ["TMPD"])
offers = json.loads(Path("offers.json").read_text())
wand = next(o for o in offers if "Hate Scratch" in o["label"])
ev = json.loads(
    subprocess.check_output(
        ["poe2", "pob", "eval-item", "--slot", "d3", "--equip-slot", wand["slot"], "--item-text", wand["item_text"], "--json"],
        text=True,
    )
)

def pack(path: Path) -> dict:
    rep = json.loads(path.read_text())
    res = {}
    for p in rep["plans"]:
        k = str(int(round(p["budget_exalted"])))
        res[k] = {
            "picks": sorted(x["label"] for x in p["picks"]),
            "spent_exalted": round(p["spent_exalted"], 4),
            "gold_fee": sum(int(x.get("gold_fee") or 0) for x in p["picks"]),
            "effective_dps": round(p["effective_dps"], 2),
            "total_ehp": round(p["total_ehp"], 2),
        }
    return res

out = {
    "day2_dps": pack(tmpd / "d2_dps.json"),
    "day2_defence": pack(tmpd / "d2_def.json"),
    "day3_dps": pack(tmpd / "d3_dps.json"),
    "day3_hate_scratch_dps_delta": round(ev.get("effective_dps_delta", ev.get("full_dps_delta", 0.0)), 2),
}
Path("upgrade_frontier.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
