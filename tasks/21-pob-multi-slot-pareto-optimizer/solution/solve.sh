#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load oracle_day2.xml --slot d2 --json >/dev/null

python3 - <<'PY'
import itertools, json, os, subprocess
from pathlib import Path

tmpd = Path(os.environ["TMPD"])
cat = json.loads(Path("upgrade_catalog.json").read_text(encoding="utf-8"))
budget = int(cat["budget_ex"])
ehp_floor = float(cat["ehp_floor"])
dps_floor = float(cat["dps_floor"])

# Write item text files for CLI what-if
item_files = {}
by_slot: dict[str, list] = {"Weapon 1": [None], "Helmet": [None], "Gloves": [None]}
for c in cat["candidates"]:
    p = tmpd / f"{c['id']}.txt"
    p.write_text(c["item_text"], encoding="utf-8")
    item_files[c["id"]] = str(p)
    by_slot[c["slot"]].append(c)

base = json.loads(subprocess.check_output(["poe2", "pob", "stats", "--slot", "d2", "--json"], text=True))

def eval_picks(picks):
    if not picks:
        return base
    cmd = ["poe2", "pob", "what-if", "--slot", "d2"]
    for c in picks:
        cmd.extend(["--equip", f"{c['slot']}={item_files[c['id']]}"])
    cmd.append("--json")
    wi = json.loads(subprocess.check_output(cmd, text=True))
    return wi["after_stats"]

rows = []
for w, h, g in itertools.product(by_slot["Weapon 1"], by_slot["Helmet"], by_slot["Gloves"]):
    picks = [x for x in (w, h, g) if x is not None]
    cost = sum(int(x["price_ex"]) for x in picks)
    if cost > budget:
        continue
    st = eval_picks(picks)
    res_ok = (
        float(st["fire_resist"]) >= 75.0
        and float(st["cold_resist"]) >= 75.0
        and float(st["lightning_resist"]) >= 75.0
    )
    attr_ok = bool(st["attributes_met"])
    rows.append({
        "item_ids": sorted(x["id"] for x in picks),
        "total_cost_ex": cost,
        "effective_dps": round(float(st["effective_dps"]), 2),
        "total_ehp": round(float(st["total_ehp"]), 2),
        "res_ok": res_ok,
        "ok": res_ok and attr_ok,
    })

def fmt(r):
    return {
        "item_ids": r["item_ids"],
        "total_cost_ex": r["total_cost_ex"],
        "effective_dps": r["effective_dps"],
        "total_ehp": r["total_ehp"],
    }

by_id = {tuple(r["item_ids"]): r for r in rows}
cheaper_wand_wins = by_id[("w_sol",)]["effective_dps"] > by_id[("w_glass",)]["effective_dps"]

dps_ehp = max((r for r in rows if r["ok"] and r["total_ehp"] >= ehp_floor), key=lambda r: r["effective_dps"])
ehp_dps = max((r for r in rows if r["ok"] and r["effective_dps"] >= dps_floor), key=lambda r: r["total_ehp"])
uncon_dps = max((r for r in rows if r["ok"]), key=lambda r: r["effective_dps"])
trap = max((r for r in rows if not r["res_ok"]), key=lambda r: r["effective_dps"])

out = {
    "baseline_effective_dps": round(float(base["effective_dps"]), 2),
    "baseline_total_ehp": round(float(base["total_ehp"]), 2),
    "cheaper_wand_wins_dps": bool(cheaper_wand_wins),
    "dps_under_ehp_floor": fmt(dps_ehp),
    "ehp_under_dps_floor": fmt(ehp_dps),
    "unconstrained_ehp_max_dps": fmt(uncon_dps),
    "raw_dps_resist_trap": fmt(trap),
}
Path("pareto_plan.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
