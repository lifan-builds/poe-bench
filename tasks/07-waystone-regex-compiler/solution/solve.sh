#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load amazon_ice_shot.xml --slot amz --json >/dev/null
poe2 wiki regex --domain waystone --avoid-hazards --archetype es_ci --max-chars 50 --json > "$TMPD/rx_esci.json"
poe2 wiki regex --domain waystone --any "waystone drop chance >= 120" --any "pack size >= 20" --max-chars 50 --json > "$TMPD/rx_juice.json"
poe2 wiki regex --domain waystone --avoid-hazards --slot amz --max-chars 50 --json > "$TMPD/rx_build.json"

python3 - <<'PY'
import json, os
from pathlib import Path

esci = json.loads((Path(os.environ["TMPD"]) / "rx_esci.json").read_text())
juice = json.loads((Path(os.environ["TMPD"]) / "rx_juice.json").read_text())
bld = json.loads((Path(os.environ["TMPD"]) / "rx_build.json").read_text())

rev_map = {}
for row in esci.get("revive_schedule", []):
    mc = row["mod_count"]
    if mc in (0, 2, 4, 6):
        rev_map[str(mc)] = int(row["revives_available"])

out = {
    "es_ci_safe_regex": esci["regex"],
    "es_ci_brick_count": len(esci["hazards"]),
    "juicing_regex": juice["regex"],
    "build_safe_regex": bld["regex"],
    "build_hazard_ids": [h["hazard_id"] for h in bld["hazards"]],
    "revives_by_mod_count": rev_map,
}
Path("regex_bundle.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
