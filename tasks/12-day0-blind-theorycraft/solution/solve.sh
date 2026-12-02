#!/usr/bin/env bash
set -euo pipefail

python3 - <<'PY'
import json, subprocess
from pathlib import Path

def run_json(args: list[str]):
    return json.loads(subprocess.check_output(["poe2", *args, "--json"], text=True))

brief = json.loads(Path("day0_brief.json").read_text())

patch_diffs = {}
for name in brief["novelty_ascendancies"]:
    res = run_json(["wiki", "ascendancy", name, "--blind", "--diff-from", brief["prev_tree_version"]])
    prim = res["primary"]
    pd = prim["patch_diff"]
    patch_diffs[name] = {
        "class_name": prim["class_name"],
        "is_new_in_patch": bool(pd["is_new_in_patch"]),
        "added_notables_count": len(pd.get("added_notables") or []),
        "removed_notables_count": len(pd.get("removed_notables") or []),
        "modified_notables_count": len(pd.get("modified_notables") or []),
    }

inv_res = run_json(["wiki", "ascendancy", brief["cannibalization_target"], "--blind"])
inv_cls = inv_res["primary"]["class_name"]
new_sibling = next(
    name for name, row in patch_diffs.items() if row["class_name"] == inv_cls and row["is_new_in_patch"]
)

probe_raw = run_json(["pob", "day0-probe", *brief["probe_ascendancies"]])
probes_by_name = {p["ascendancy_name"]: p for p in probe_raw["probes"]}

probes_out = {}
for name in brief["probe_ascendancies"]:
    p = probes_by_name[name]
    hc = p.get("hc_tail_risk") or {}
    probes_out[name] = {
        "template": p["template"],
        "best_8pt_dps_mult": round(p["best_8pt_dps"]["dps_mult"], 4),
        "best_8pt_ehp_mult": round(p["best_8pt_ehp"]["ehp_mult"], 4),
        "has_inflation_warnings": bool(p.get("inflation_warnings")),
        "zero_spirit_tax": bool(hc.get("zero_spirit_tax")),
        "bleed_poison_es_safe": bool(hc.get("bleed_poison_es_safe")),
    }

def get_delta(asc: str, notable: str) -> dict:
    return next(n for n in probes_by_name[asc]["notable_deltas"] if n["notable_name"] == notable)

out = {
    "patch_diffs": patch_diffs,
    "invoker_new_sibling_ascendancy": new_sibling,
    "probes": probes_out,
    "key_checks": {
        "infernalist_pyromantic_pact_unmodeled_tags": sorted(
            get_delta("Infernalist", "Pyromantic Pact").get("unmodeled_tags") or []
        ),
        "varashta_instruments_of_power_dps_mult": round(
            get_delta("Disciple of Varashta", "Instruments of Power")["dps_mult"], 4
        ),
        "martial_artist_runic_meridians_ehp_mult": round(
            get_delta("Martial Artist", "Runic Meridians")["ehp_mult"], 4
        ),
        "warbringer_turtle_charm_block_chance": round(
            get_delta("Warbringer", "Turtle Charm")["block_chance"], 2
        ),
    },
}
Path("day0_report.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
