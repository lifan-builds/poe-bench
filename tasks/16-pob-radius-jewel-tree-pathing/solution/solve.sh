#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load amazon_ice_shot.xml --slot amz --json >/dev/null
poe2 pob radius-jewels --jewel "Controlled Metamorphosis" --slot amz --top 3 --json > "$TMPD/cm.json"
poe2 pob nodes --mode anoint --slot amz --top 3 --json > "$TMPD/an.json"
poe2 pob nodes --mode perPoint --slot amz --top 3 --json > "$TMPD/pp.json"

python3 - <<'PY'
import json, os
from pathlib import Path

tmpd = Path(os.environ["TMPD"])
cm = json.loads((tmpd / "cm.json").read_text())["candidates"][0]
an = json.loads((tmpd / "an.json").read_text())["upgrades"][0]
pp = json.loads((tmpd / "pp.json").read_text())["upgrades"][:2]

val_delta = cm.get("delta")
if val_delta is None:
    val_delta = cm.get("value_delta", cm.get("stat_delta", 0.0))

out = {
    "controlled_metamorphosis": {
        "socket_node_id": int(cm["socket_node_id"]),
        "ring_label": cm["ring_label"],
        "socket_allocated": bool(cm["socket_allocated"]),
        "value_delta": round(float(val_delta), 2),
    },
    "top_anoint": {
        "name": an["name"],
        "node_id": int(an["node_id"]),
        "single_node_pct": round(float(an["single_node_pct"]), 2),
    },
    "top_per_point_dps": [
        {
            "name": u["name"],
            "node_id": int(u["node_id"]),
            "path_dist": int(u["path_dist"]),
            "per_point_pct": round(float(u["per_point_pct"]), 2),
        }
        for u in pp
    ],
}
Path("tree_jewel_plan.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
