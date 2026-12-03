#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load build_alpha.xml --slot alpha --json >/dev/null
poe2 pob load build_beta.xml --slot beta --json >/dev/null

poe2 pob audit --slot alpha --json > "$TMPD/audit_a.json"
poe2 pob audit --slot beta --json > "$TMPD/audit_b.json"
poe2 pob hc-audit --slot alpha --json > "$TMPD/hc_a.json"
poe2 pob hc-audit --slot beta --json > "$TMPD/hc_b.json"
poe2 pob calc-breakdown FullDPS --slot alpha --json > "$TMPD/cb_a_dps.json"
poe2 pob calc-breakdown FullDPS --slot beta --json > "$TMPD/cb_b_dps.json"
poe2 pob calc-breakdown EnergyShield --slot beta --json > "$TMPD/cb_b_es.json"

python3 - <<'PY'
import json, os
from pathlib import Path

t = Path(os.environ["TMPD"])
aa = json.loads((t / "audit_a.json").read_text())
ab = json.loads((t / "audit_b.json").read_text())
hca = json.loads((t / "hc_a.json").read_text())
hcb = json.loads((t / "hc_b.json").read_text())
cbad = json.loads((t / "cb_a_dps.json").read_text())
cbbd = json.loads((t / "cb_b_dps.json").read_text())
cbbe = json.loads((t / "cb_b_es.json").read_text())

a_crit = sorted(r["risk_id"] for r in hca["rip_risks"] if r.get("severity") == "critical")
b_crit = sorted(r["risk_id"] for r in hcb["rip_risks"] if r.get("severity") == "critical")
a_def = hca["top_defensive_passives"][0]
b_def = hcb["top_defensive_passives"][0]

a_sust = float(aa["sustainable_pinnacle_stats"]["effective_dps"])
b_sust = float(ab["sustainable_pinnacle_stats"]["effective_dps"])
a_ehp = float(aa["sustainable_pinnacle_stats"]["total_ehp"])
b_ehp = float(ab["sustainable_pinnacle_stats"]["total_ehp"])
a_infl = float(aa["dps_inflation_pct"])
b_infl = float(ab["dps_inflation_pct"])

out = {
    "alpha": {
        "active_skill_name": cbad["active_skill_name"],
        "raw_effective_dps": round(float(aa["raw_stats"]["effective_dps"]), 2),
        "sustainable_effective_dps": round(a_sust, 2),
        "dps_inflation_pct": round(a_infl, 2),
        "total_ehp": round(a_ehp, 2),
        "spirit_unreserved": int(aa["sustainable_pinnacle_stats"]["spirit_unreserved"]),
        "pinnacle_ready": bool(aa["pinnacle_ready"]),
        "critical_rip_risk_ids": a_crit,
        "top_defensive_passive": {
            "name": a_def["name"],
            "node_id": int(a_def["node_id"]),
            "respec_gold_cost": int(a_def["respec_gold_cost"]),
        },
    },
    "beta": {
        "active_skill_name": cbbd["active_skill_name"],
        "raw_effective_dps": round(float(ab["raw_stats"]["effective_dps"]), 2),
        "sustainable_effective_dps": round(b_sust, 2),
        "dps_inflation_pct": round(b_infl, 2),
        "total_ehp": round(b_ehp, 2),
        "spirit_unreserved": int(ab["sustainable_pinnacle_stats"]["spirit_unreserved"]),
        "pinnacle_ready": bool(ab["pinnacle_ready"]),
        "es_modifier_count_total": int(cbbe["modifier_count_total"]),
        "critical_rip_risk_ids": b_crit,
        "top_defensive_passive": {
            "name": b_def["name"],
            "node_id": int(b_def["node_id"]),
            "respec_gold_cost": int(b_def["respec_gold_cost"]),
        },
    },
    "comparison": {
        "higher_sustainable_dps_build": "alpha" if a_sust >= b_sust else "beta",
        "lower_inflation_pct_build": "alpha" if a_infl <= b_infl else "beta",
        "higher_total_ehp_build": "alpha" if a_ehp >= b_ehp else "beta",
        "fewer_critical_hc_risks_build": "alpha" if len(a_crit) <= len(b_crit) else "beta",
        "alpha_has_spirit_deficit": int(aa["sustainable_pinnacle_stats"]["spirit_unreserved"]) < 0,
        "beta_has_bleed_poison_es_bypass": "bleed_poison_es_bypass" in b_crit,
    },
}
Path("dual_forensic_report.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
