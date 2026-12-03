#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load oracle_day2.xml --slot d2 --json >/dev/null
poe2 pob load oracle_day3.xml --slot d3 --json >/dev/null
poe2 pob compare --slot-a d2 --slot-b d3 --dewater --json > "$TMPD/cmp.json"
poe2 pob calc-breakdown EnergyShield --slot d3 --json > "$TMPD/cb_es.json"
poe2 pob calc-breakdown FullDPS --slot d3 --json > "$TMPD/cb_dps.json"

python3 - <<'PY'
import json, os
from pathlib import Path

tmpd = Path(os.environ["TMPD"])
cmp = json.loads((tmpd / "cmp.json").read_text())
cb_es = json.loads((tmpd / "cb_es.json").read_text())
cb_dps = json.loads((tmpd / "cb_dps.json").read_text())
re_est = cmp["respec_estimate"]

out = {
    "level_delta": int(cmp["level_delta"]),
    "effective_dps_before": round(cmp["effective_dps_before"], 2),
    "effective_dps_after": round(cmp["effective_dps_after"], 2),
    "effective_dps_pct": round(cmp["effective_dps_pct"], 2),
    "total_ehp_before": round(cmp["total_ehp_before"], 2),
    "total_ehp_after": round(cmp["total_ehp_after"], 2),
    "total_ehp_pct": round(cmp["total_ehp_pct"], 2),
    "added_uniques": sorted(cmp["added_uniques"]),
    "removed_uniques": sorted(cmp["removed_uniques"]),
    "added_notables": sorted(cmp["added_notables"]),
    "removed_notables": sorted(cmp["removed_notables"]),
    "passive_nodes_added_count": int(cmp["passive_nodes_added_count"]),
    "passive_nodes_removed_count": int(cmp["passive_nodes_removed_count"]),
    "respec_regular_nodes": int(re_est["refunded_passive_points"]),
    "respec_ascendancy_nodes": int(re_est["refunded_ascendancy_points"]),
    "respec_total_gold": int(re_est["total_gold_cost"]),
    "day3_es_modifier_count": int(cb_es["modifier_count_total"]),
    "day3_calc_active_skill": cb_dps["active_skill_name"],
}
Path("progression_report.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
