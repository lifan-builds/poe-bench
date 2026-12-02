#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load amazon_ice_shot.xml --slot hc --json >/dev/null
poe2 pob hc-audit --slot hc --top-nodes 5 --json > "$TMPD/hc.json"
poe2 pob runes --slot hc --offline-prices --json > "$TMPD/runes.json"

python3 - <<'PY'
import json, os
from pathlib import Path

hc = json.loads((Path(os.environ["TMPD"]) / "hc.json").read_text())
rn = json.loads((Path(os.environ["TMPD"]) / "runes.json").read_text())

recs = rn["recommendations"]
tacati_sockets = sum(r["sockets_allocated"] for r in recs if r["augment_name"] == "Soul Core of Tacati")

out = {
    "max_hits": hc["max_hits"],
    "chaos_es_effective_pool": hc["chaos_es_effective_pool"],
    "bleed_poison_life_pool": hc["bleed_poison_life_pool"],
    "has_chaos_inoculation": hc["has_chaos_inoculation"],
    "pinnacle_ready": hc["pinnacle_ready"],
    "respec_gold_per_point": hc["respec_gold_per_point"],
    "critical_rip_risk_ids": [r["risk_id"] for r in hc["rip_risks"] if r["severity"] == "critical"],
    "top_2_defensive_passives": [
        {
            "name": n["name"],
            "path_dist": n["path_dist"],
            "ehp_pct": n["ehp_pct"],
            "respec_gold_cost": n["respec_gold_cost"],
        }
        for n in hc["top_defensive_passives"][:2]
    ],
    "rune_plan": {
        "total_available_sockets": rn["total_available_sockets"],
        "armour_sockets": rn["armour_sockets"],
        "weapon_sockets": rn["weapon_sockets"],
        "chaos_resist_deficit_before": rn["resist_deficits_before"]["chaos"],
        "tacati_socket_count": tacati_sockets,
        "all_recommendations_overwritable": all(r["can_overwrite_in_socket"] for r in recs),
        "pob_verified_dps_delta": rn["pob_verified_dps_delta"],
        "pob_verified_ehp_delta": rn["pob_verified_ehp_delta"],
        "chaos_resist_after": rn["pob_verified_resists_after"]["chaos"],
    },
}
Path("hc_plan.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
