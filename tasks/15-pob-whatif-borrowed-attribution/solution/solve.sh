#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load oracle_day2.xml --slot d2 --json >/dev/null
poe2 pob load oracle_day3.xml --slot d3 --json >/dev/null
poe2 pob what-if --slot d2 --borrow-from d3 \
  --borrow-slot "Weapon 1" \
  --borrow-slot "Helmet" \
  --borrow-slot "Gloves" \
  --borrow-slot "Body Armour" \
  --json > "$TMPD/wi.json"

python3 - <<'PY'
import json, os
from pathlib import Path

slots = json.loads(Path("borrow_slots.json").read_text())["slots"]
wi = json.loads((Path(os.environ["TMPD"]) / "wi.json").read_text())

per_slot = {}
for pa in wi["piece_attributions"]:
    lbl = (pa.get("label") or "").lower()
    matched = next((s for s in slots if s.lower() in lbl), None)
    if matched:
        per_slot[matched] = {
            "effective_dps_delta": round(pa["effective_dps_delta"], 2),
            "total_ehp_delta": round(pa["total_ehp_delta"], 2),
        }

out = {
    "baseline_effective_dps": round(wi["baseline_stats"]["effective_dps"], 2),
    "baseline_total_ehp": round(wi["baseline_stats"]["total_ehp"], 2),
    "combined_effective_dps_delta": round(wi["effective_dps_delta"], 2),
    "combined_effective_dps_pct": round(wi["effective_dps_pct"], 2),
    "combined_total_ehp_delta": round(wi["total_ehp_delta"], 2),
    "interaction_effective_dps_delta": round(wi["interaction_effective_dps_delta"], 2),
    "rolled_back": bool(wi["rolled_back"]),
    "top_dps_slot": max(slots, key=lambda s: per_slot[s]["effective_dps_delta"]),
    "top_ehp_slot": max(slots, key=lambda s: per_slot[s]["total_ehp_delta"]),
    "per_slot": per_slot,
}
Path("attribution_report.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
