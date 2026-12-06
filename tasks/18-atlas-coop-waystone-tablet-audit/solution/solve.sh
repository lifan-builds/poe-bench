#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load player1_amazon.xml --slot p1 --json >/dev/null
poe2 wiki regex --domain waystone --avoid-hazards --slot p1 --archetype ci --max-chars 50 --json > "$TMPD/duo.json"
poe2 wiki regex --domain tablet --preset breach_juice --max-chars 50 --json > "$TMPD/tab.json"
poe2 wiki regex --domain relic --preset sekhema_boss_carry --max-chars 50 --json > "$TMPD/rel.json"

python3 - <<'PY'
import json, os, re
from pathlib import Path

tmp = Path(os.environ["TMPD"])
duo = json.loads((tmp / "duo.json").read_text())
tab = json.loads((tmp / "tab.json").read_text())
rel = json.loads((tmp / "rel.json").read_text())
rx = duo["regex"]
pat = rx[2:-1] if rx.startswith('!"') and rx.endswith('"') else rx

cards = json.loads(Path("map_pool.json").read_text())
safe, unsafe = [], []
for c in cards:
    if re.search(pat, c["text"], re.IGNORECASE):
        unsafe.append(c["id"])
    else:
        safe.append(c["id"])

out = {
    "duo_safe_regex": rx,
    "safe_for_both": sorted(safe),
    "unsafe_for_duo": sorted(unsafe),
    "tablet_breach_regex": tab["regex"],
    "relic_honour_speed_regex": rel["regex"],
}
Path("coop_atlas_report.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
