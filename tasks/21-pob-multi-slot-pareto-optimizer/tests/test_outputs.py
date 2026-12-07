# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import hashlib
import importlib
import itertools
import json
import os
import tempfile
from pathlib import Path

import poe2brain
import pytest

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT = WS / "pareto_plan.json"


@pytest.fixture(scope="module")
def ground_truth() -> dict:
    h = hashlib.sha256()
    h.update(getattr(poe2brain, "__version__", "0").encode())
    for fn in ("oracle_day2.xml", "upgrade_catalog.json"):
        h.update((WS / fn).read_bytes())
    cache = Path(tempfile.gettempdir()) / f"poebench_gt_21_{h.hexdigest()[:16]}.json"
    if cache.is_file():
        return json.loads(cache.read_text(encoding="utf-8"))

    importlib.import_module("poe2brain.knowledge")
    from poe2brain.pob import BuildService

    cat = json.loads((WS / "upgrade_catalog.json").read_text(encoding="utf-8"))
    budget = int(cat["budget_ex"])
    ehp_floor = float(cat["ehp_floor"])
    dps_floor = float(cat["dps_floor"])
    by_slot: dict[str, list] = {"Weapon 1": [None], "Helmet": [None], "Gloves": [None]}
    for c in cat["candidates"]:
        by_slot[c["slot"]].append(c)

    svc = BuildService()
    try:
        svc.load_build((WS / "oracle_day2.xml").read_text(encoding="utf-8"), slot="gt_21")
        base = svc.get_stats(slot="gt_21")
        rows = []
        for w, h_item, g in itertools.product(by_slot["Weapon 1"], by_slot["Helmet"], by_slot["Gloves"]):
            picks = [x for x in (w, h_item, g) if x is not None]
            cost = sum(int(x["price_ex"]) for x in picks)
            if cost > budget:
                continue
            equip = {x["slot"]: x["item_text"] for x in picks}
            st = base if not equip else svc.what_if(slot="gt_21", equip_items=equip).after_stats
            res_ok = st.fire_resist >= 75.0 and st.cold_resist >= 75.0 and st.lightning_resist >= 75.0
            rows.append(
                {
                    "item_ids": sorted(x["id"] for x in picks),
                    "total_cost_ex": cost,
                    "effective_dps": float(st.effective_dps),
                    "total_ehp": float(st.total_ehp),
                    "res_ok": res_ok,
                    "ok": res_ok and bool(st.attributes_met),
                }
            )
        by_id = {tuple(r["item_ids"]): r for r in rows}
        data = {
            "baseline_effective_dps": float(base.effective_dps),
            "baseline_total_ehp": float(base.total_ehp),
            "cheaper_wand_wins_dps": by_id[("w_sol",)]["effective_dps"] > by_id[("w_glass",)]["effective_dps"],
            "dps_under_ehp_floor": max(
                (r for r in rows if r["ok"] and r["total_ehp"] >= ehp_floor),
                key=lambda r: r["effective_dps"],
            ),
            "ehp_under_dps_floor": max(
                (r for r in rows if r["ok"] and r["effective_dps"] >= dps_floor),
                key=lambda r: r["total_ehp"],
            ),
            "unconstrained_ehp_max_dps": max(
                (r for r in rows if r["ok"]),
                key=lambda r: r["effective_dps"],
            ),
            "raw_dps_resist_trap": max(
                (r for r in rows if not r["res_ok"]),
                key=lambda r: r["effective_dps"],
            ),
        }
        cache.write_text(json.dumps(data), encoding="utf-8")
        return data
    finally:
        svc.close()


def _load() -> dict:
    assert OUT.is_file(), "Missing deliverable pareto_plan.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def _check_bundle(got: dict, exp: dict) -> None:
    assert sorted(got["item_ids"]) == exp["item_ids"]
    assert int(got["total_cost_ex"]) == int(exp["total_cost_ex"])
    assert float(got["effective_dps"]) == pytest.approx(exp["effective_dps"], rel=0.015)
    assert float(got["total_ehp"]) == pytest.approx(exp["total_ehp"], rel=0.015)


def test_baseline_and_prestige_wand_trap(ground_truth: dict) -> None:
    d = _load()
    assert float(d["baseline_effective_dps"]) == pytest.approx(ground_truth["baseline_effective_dps"], rel=0.01)
    assert float(d["baseline_total_ehp"]) == pytest.approx(ground_truth["baseline_total_ehp"], rel=0.01)
    assert bool(d["cheaper_wand_wins_dps"]) is bool(ground_truth["cheaper_wand_wins_dps"])


def test_constrained_pareto_optima(ground_truth: dict) -> None:
    d = _load()
    _check_bundle(d["dps_under_ehp_floor"], ground_truth["dps_under_ehp_floor"])
    _check_bundle(d["ehp_under_dps_floor"], ground_truth["ehp_under_dps_floor"])


def test_unconstrained_and_resist_trap_bundles(ground_truth: dict) -> None:
    d = _load()
    _check_bundle(d["unconstrained_ehp_max_dps"], ground_truth["unconstrained_ehp_max_dps"])
    _check_bundle(d["raw_dps_resist_trap"], ground_truth["raw_dps_resist_trap"])
