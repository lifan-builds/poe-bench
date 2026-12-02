#!/usr/bin/env bash
set -euo pipefail

python3 - <<'PY'
import json, re, subprocess
from pathlib import Path

item_txt = Path("sorrow_torc.txt").read_text(encoding="utf-8")

def run_json(args: list[str]):
    return json.loads(subprocess.check_output(["poe2", *args, "--json"], text=True))

top = run_json([
    "craft", "odds", "--base", "Solar Amulet", "--ilvl", "82",
    "--target", "% increased maximum Energy Shield",
    "--item-text", item_txt, "--protect-existing",
])
chaos = run_json([
    "craft", "odds", "--base", "Solar Amulet", "--ilvl", "82",
    "--lever", "Chaos Orb", "--target", "% increased maximum Energy Shield",
    "--item-text", item_txt, "--protect-existing",
])
cryst = run_json([
    "craft", "odds", "--base", "Solar Amulet", "--ilvl", "82",
    "--lever", "Perfect Essence of Enhancement",
    "--omen", "Omen of Sinistral Crystallisation",
    "--target", "Global Armour, Evasion and Energy Shield",
    "--item-text", item_txt, "--protect-existing",
])
plan = run_json([
    "craft", "plan", "--base", "Solar Amulet", "--ilvl", "82",
    "--target", "% increased maximum Energy Shield",
    "--item-text", item_txt, "--sims", "300",
])
greater = run_json([
    "craft", "odds", "--base", "Warmonger Bow", "--ilvl", "82",
    "--lever", "Greater Exalted Orb", "--target", "% Physical Damage",
])
perfect = run_json([
    "craft", "odds", "--base", "Warmonger Bow", "--ilvl", "82",
    "--lever", "Perfect Exalted Orb", "--target", "% Physical Damage",
])

def col(notes: str) -> float:
    return float(re.search(r"collateral_risk=([0-9.]+)%", notes).group(1))

min_ilvl = int(re.search(r"min_ilvl=(\d+)", top["notes"]).group(1))
step0 = plan["policy_steps"][0]

out = {
    "mid_craft_rescue": {
        "top_action_label": top["action_label"],
        "top_collateral_risk_pct": col(top["notes"]),
        "sniped_min_ilvl": min_ilvl,
        "top_hit_probability": top["hit_probability"],
        "top_eligible_pool_weight": top["eligible_pool_weight"],
        "raw_chaos_collateral_risk_pct": col(chaos["notes"]),
        "raw_chaos_hit_probability": chaos["hit_probability"],
        "sinistral_crystallisation_collateral_risk_pct": col(cryst["notes"]),
        "policy_uses_whittling": "Omen of Whittling" in step0["recommended_action"],
        "policy_avoids_restart": step0["on_miss"] != "restart_base",
    },
    "warmonger_bow_exalt": {
        "greater": {
            "eligible_pool_weight": greater["eligible_pool_weight"],
            "target_weight": greater["target_weight"],
            "hit_probability": greater["hit_probability"],
            "expected_attempts_to_hit": greater["expected_attempts_to_hit"],
        },
        "perfect": {
            "eligible_pool_weight": perfect["eligible_pool_weight"],
            "target_weight": perfect["target_weight"],
            "hit_probability": perfect["hit_probability"],
            "expected_attempts_to_hit": perfect["expected_attempts_to_hit"],
        },
        "perfect_over_greater_speedup": round(
            greater["expected_attempts_to_hit"] / perfect["expected_attempts_to_hit"], 4
        ),
    },
}
Path("crafting_decisions.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
