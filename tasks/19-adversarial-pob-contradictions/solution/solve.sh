#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load build_a_fake_rage.xml --slot a --json >/dev/null
poe2 pob load build_b_real_rage.xml --slot b --json >/dev/null
poe2 pob load build_c_lowlife_es.xml --slot c --json >/dev/null

poe2 pob audit --slot a --json > "$TMPD/audit_a.json"
poe2 pob audit --slot b --json > "$TMPD/audit_b.json"
poe2 pob hc-audit --slot c --json > "$TMPD/hc_c.json"

python3 - <<'PY'
import json, os
from pathlib import Path

tmp = Path(os.environ["TMPD"])
audit_a = json.loads((tmp / "audit_a.json").read_text(encoding="utf-8"))
audit_b = json.loads((tmp / "audit_b.json").read_text(encoding="utf-8"))
hc_c = json.loads((tmp / "hc_c.json").read_text(encoding="utf-8"))

a_flags = sorted(f["flag"] for f in audit_a.get("stripped_flags", []))
b_flags = sorted(f["flag"] for f in audit_b.get("stripped_flags", []))
b_warnings = list(audit_b.get("warning_codes", []))
b_prov = audit_b.get("buff_provenance") or {}
c_crit = [r["risk_id"] for r in hc_c.get("rip_risks", []) if r.get("severity") == "critical"]

out = {
    "build_a_fake_rage": {
        "stripped_flags": a_flags,
        "rage_stripped": "multiplierRage" in a_flags,
        "buff_provenance_keys": sorted(b_prov.keys()) if False else sorted((audit_a.get("buff_provenance") or {}).keys()),
        "raw_effective_dps": float(audit_a["raw_stats"]["effective_dps"]),
        "sustainable_effective_dps": float(audit_a["sustainable_pinnacle_stats"]["effective_dps"]),
    },
    "build_b_real_rage": {
        "stripped_flags": b_flags,
        "rage_stripped": "multiplierRage" in b_flags,
        "flask_2_stripped": any("flask 2" in f.lower() or "flask2" in f.lower() for f in b_flags),
        "rage_backing_sources": list(b_prov.get("Rage", [])),
        "warning_codes": b_warnings,
        "has_conditional_support_padding": "conditional_support_padding" in b_warnings,
        "has_totem_per_totem_dps": "totem_per_totem_dps" in b_warnings,
    },
    "build_c_lowlife_es": {
        "has_chaos_inoculation": bool(hc_c["has_chaos_inoculation"]),
        "bleed_poison_life_pool": float(hc_c["bleed_poison_life_pool"]),
        "chaos_es_effective_pool": float(hc_c["chaos_es_effective_pool"]),
        "critical_rip_risk_ids": c_crit,
        "has_bleed_poison_es_bypass": "bleed_poison_es_bypass" in c_crit,
        "has_chaos_2x_es_vulnerability": "chaos_2x_es_vulnerability" in c_crit,
    },
}

Path("forensic_audit.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
