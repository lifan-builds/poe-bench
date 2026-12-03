#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load player1_amazon.xml --slot p1 --json >/dev/null
poe2 wiki regex --slot p1 --archetype ci --tablet-preset breach_juice --relic-preset sekhema_speed_carry --json > "$TMPD/duo.json"

python3 - <<'PY'
import json, os, re
from pathlib import Path

duo = json.loads((Path(os.environ["TMPD"]) / "duo.json").read_text())
rx = duo["safe_runnable_regex"]["regex"]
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
    "tablet_breach_regex": duo["tablet_regex"]["regex"],
    "relic_honour_speed_regex": duo["relic_regex"]["regex"],
}
Path("coop_atlas_report.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
