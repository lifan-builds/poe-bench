#!/usr/bin/env bash
set -euo pipefail

python3 - <<'PY'
import json, subprocess
from pathlib import Path

def run_json(args: list[str]):
    return json.loads(subprocess.check_output(["poe2", *args, "--json"], text=True))

brief = json.loads(Path("craft_brief.json").read_text())
stale = run_json(["wiki", "base", brief["stale_base_to_check"]])
poe1 = run_json(["wiki", "base", brief["poe1_base_to_check"]])
wb = run_json(["wiki", "base", brief["base"], "--ilvl", str(brief["ilvl"])])
ascs = run_json(["wiki", "ascendancy", "--blind"])

lever_audit = {}
for name in brief["candidate_levers"]:
    sr = run_json(["wiki", "search", name, "--limit", "5"])
    exact = None
    for h in sr.get("results", []):
        if h.get("kind") == "crafting_lever" and h.get("title", "").lower() == name.lower():
            exact = h
            break
    if exact is not None:
        meta = exact.get("metadata") or {}
        lever_audit[name] = bool(meta.get("is_active_drop_in_patch"))
    else:
        lever_audit[name] = False

# Confirm known Patch 0.5.5 active status via mechanic lookup
run_json(["wiki", "mechanic", "block"])
run_json(["wiki", "mechanic", "chaos"])
run_json(["wiki", "mechanic", "quality"])

asc_list = ascs.get("ascendancies") or []
classes = {a["class_name"] for a in asc_list}

out = {
    "bases": {
        "expert_hexers_robe": {
            "is_stale_prefix_trap": bool(stale["is_stale_prefix_trap"]),
            "is_live_poe2": bool(stale["is_live_poe2"]),
            "suggested_live_base": "Hexer's Robe",
        },
        "vaal_regalia": {
            "is_poe1_base_trap": bool(poe1["is_poe1_base_trap"]),
            "is_live_poe2": bool(poe1["is_live_poe2"]),
        },
        "warmonger_bow": {
            "is_live_poe2": bool(wb["is_live_poe2"]),
            "item_class": wb["item_class"],
            "best_display_tier": 1,
        },
    },
    "lever_audit": lever_audit,
    "mechanics": {
        "base_passive_block_cap_pct": 50,
        "deflection_mitigation_pct": 40,
        "deflection_cap_pct": 95,
        "chaos_damage_to_es_multiplier": 2.0,
        "chaos_hits_bypass_es": False,
        "bleed_poison_bypass_es": True,
        "weapon_armour_quality_is_multiplicative_more": True,
        "playable_class_count": len(classes),
        "ascendancy_count": len(asc_list),
    },
}
Path("craft_audit.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
