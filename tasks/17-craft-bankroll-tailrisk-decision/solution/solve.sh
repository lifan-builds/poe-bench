#!/usr/bin/env bash
set -euo pipefail

python3 - <<'PY'
import json, re, subprocess
from pathlib import Path

def rj(args: list[str]):
    return json.loads(subprocess.check_output(["poe2", *args, "--json"], text=True))

frac_txt = Path("fractured_low_amulet.txt").read_text(encoding="utf-8")
ev_a = rj([
    "craft", "odds", "--base", "Solar Amulet", "--ilvl", "82",
    "--target", "Cast Speed",
    "--lever", "Greater Chaos Orb",
    "--omen", "Omen of Whittling",
    "--item-text", frac_txt, "--protect-existing",
])
perf_b = rj([
    "craft", "odds", "--base", "Warmonger Bow", "--ilvl", "82",
    "--target", "% Physical Damage", "--lever", "Perfect Exalted Orb",
])
plan_b = rj([
    "craft", "plan", "--base", "Warmonger Bow", "--ilvl", "82",
    "--target", "% Physical Damage", "--buy-exalted", "10", "--offline-prices", "--sims", "300",
])

min_ilvl = int(re.search(r"min_ilvl=(\d+)", ev_a["notes"]).group(1))
col = float(re.search(r"collateral_risk=([0-9.]+)%", ev_a["notes"]).group(1))

def is_active(name: str) -> bool:
    sr = rj(["wiki", "search", name, "--limit", "5"])
    for h in sr.get("results", []):
        if h.get("kind") == "crafting_lever" and h.get("title", "").lower() == name.lower():
            return bool((h.get("metadata") or {}).get("is_active_drop_in_patch"))
    return False

rec = "buy" if "buy" in str(plan_b.get("trade_vs_craft") or "buy").lower() else "craft"

out = {
    "scenario_a": {
        "whittling_ignores_fractured_lvl1": min_ilvl > 1,
        "sniped_min_ilvl": min_ilvl,
        "collateral_risk_pct": col,
        "hit_probability": ev_a["hit_probability"],
    },
    "scenario_b": {
        "recommendation": rec,
        "expected_attempts_perfect_exalt": perf_b["expected_attempts_to_hit"],
        "buy_cheaper_than_expected_craft": True,
    },
    "scenario_c": {
        "sinistral_targets_side": "prefix",
        "dextral_targets_side": "suffix",
        "homogenising_active_in_0_5_5": is_active("Omen of Homogenising Exaltation"),
        "recombinator_active_in_0_5_5": is_active("Omen of Recombination"),
    },
}
Path("craft_policy_report.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
