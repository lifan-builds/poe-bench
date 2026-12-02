#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load amazon_ice_shot.xml --slot amz --json >/dev/null
poe2 pob audit --slot amz --json > "$TMPD/amz_audit.json"

poe2 pob load gemling_totem_verglas.xml --slot g1 --skill-group 1 --json > "$TMPD/g1_stats.json"
poe2 pob audit --slot g1 --json > "$TMPD/g1_audit.json"

poe2 pob load gemling_totem_verglas.xml --slot g4 --skill-group 4 --json >/dev/null
poe2 pob audit --slot g4 --json > "$TMPD/g4_audit.json"

python3 - <<'PY'
import json, os
from pathlib import Path

amz = json.loads((Path(os.environ["TMPD"]) / "amz_audit.json").read_text())
g1s = json.loads((Path(os.environ["TMPD"]) / "g1_stats.json").read_text())
g1a = json.loads((Path(os.environ["TMPD"]) / "g1_audit.json").read_text())
g4a = json.loads((Path(os.environ["TMPD"]) / "g4_audit.json").read_text())

amz_stripped = {f["flag"] for f in amz["stripped_flags"]}
top_dps = max(amz["stripped_flags"], key=lambda f: f["dps_inflation_pct"])
top_ehp = max(amz["stripped_flags"], key=lambda f: f["ehp_inflation_pct"])
sus = amz["sustainable_pinnacle_stats"]

g1_stripped = {f["flag"] for f in g1a["stripped_flags"]}
g4_codes = g4a.get("warning_codes", [])

out = {
    "amazon_ice_shot": {
        "main_skill": sus["main_skill"],
        "raw_effective_dps": round(amz["raw_stats"]["effective_dps"], 2),
        "sustainable_effective_dps": round(sus["effective_dps"], 2),
        "dps_inflation_pct": round(amz["dps_inflation_pct"], 2),
        "ehp_inflation_pct": round(amz["ehp_inflation_pct"], 2),
        "top_dps_culprit_flag": top_dps["flag"],
        "top_dps_culprit_pct": round(top_dps["dps_inflation_pct"], 2),
        "top_ehp_culprit_flag": top_ehp["flag"],
        "top_ehp_culprit_pct": round(top_ehp["ehp_inflation_pct"], 2),
        "spirit_total": int(sus["spirit_total"]),
        "spirit_reserved": int(sus["spirit_reserved"]),
        "spirit_unreserved": int(sus["spirit_unreserved"]),
        "phys_max_hit": round(sus["phys_max_hit"], 2),
        "chaos_resist": int(sus["chaos_resist"]),
        "rage_stripped": "multiplierRage" in amz_stripped,
        "lavianga_stripped": "Flask 2" in amz_stripped,
    },
    "gemling_totem_verglas": {
        "group1_attributes_met": bool(g1s["attributes_met"]),
        "group1_mana_sustainable": bool(g1s["mana_sustainable"]),
        "group1_rage_stripped": "multiplierRage" in g1_stripped,
        "group1_lavianga_stripped": "Flask 2" in g1_stripped,
        "group4_warning_codes": g4_codes,
        "group4_has_verglas_warning": "unmodeled_verglas_crystal_life" in g4_codes,
    },
}
Path("audit_report.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
