# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path

import poe2brain
import pytest
from pydantic import TypeAdapter

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT = WS / "upgrade_frontier.json"
BUDGETS = [1, 100, 265]


def _gt_cache_path() -> Path:
    h = hashlib.sha256()
    h.update(getattr(poe2brain, "__version__", "0").encode())
    for name in ("oracle_day2.xml", "oracle_day3.xml", "offers.json"):
        h.update((WS / name).read_bytes())
    return Path(tempfile.gettempdir()) / f"poebench_gt_04_{h.hexdigest()[:16]}.json"


@pytest.fixture(scope="module")
def ground_truth() -> dict:
    cache_file = _gt_cache_path()
    if cache_file.is_file():
        return json.loads(cache_file.read_text(encoding="utf-8"))

    import importlib

    importlib.import_module("poe2brain.knowledge")
    from poe2brain.pob import BuildService
    from poe2brain.pob.budget import BudgetOffer, plan_budget_upgrades

    offers = TypeAdapter(list[BudgetOffer]).validate_json((WS / "offers.json").read_bytes())
    svc = BuildService()
    try:
        svc.load_build((WS / "oracle_day2.xml").read_text(encoding="utf-8"), slot="gt_d2")
        svc.load_build((WS / "oracle_day3.xml").read_text(encoding="utf-8"), slot="gt_d3")
        d2_dps = plan_budget_upgrades(svc, slot="gt_d2", offers=offers, budgets=BUDGETS, objective="dps")
        d2_def = plan_budget_upgrades(svc, slot="gt_d2", offers=offers, budgets=BUDGETS, objective="defence")
        d3_dps = plan_budget_upgrades(svc, slot="gt_d3", offers=offers, budgets=BUDGETS, objective="dps")
        wand = next(o for o in offers if "Hate Scratch" in o.label)
        wand_eval = svc.diff_item(wand.item_text, target_slot=wand.slot, slot="gt_d3")

        def pack(rep):
            return {
                str(int(p.budget_exalted)): {
                    "picks": sorted(x.label for x in p.picks),
                    "spent_exalted": p.spent_exalted,
                    "gold_fee": sum(int(x.gold_fee or 0) for x in p.picks),
                    "effective_dps": p.effective_dps,
                    "total_ehp": p.total_ehp,
                }
                for p in rep.plans
            }

        data = {
            "day2_dps": pack(d2_dps),
            "day2_defence": pack(d2_def),
            "day3_dps": pack(d3_dps),
            "wand_delta": getattr(wand_eval, "effective_dps_delta", wand_eval.full_dps_delta),
        }
        cache_file.write_text(json.dumps(data), encoding="utf-8")
        return data
    finally:
        svc.close()


def _load() -> dict:
    assert OUT.is_file(), "Missing upgrade_frontier.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


@pytest.mark.parametrize("scenario", ["day2_dps", "day2_defence", "day3_dps"])
def test_scenario_frontier_matches_engine(ground_truth: dict, scenario: str) -> None:
    got_sc = _load()[scenario]
    gt_sc = ground_truth[scenario]
    for key, exp in gt_sc.items():
        assert key in got_sc, f"Missing budget key {key} in {scenario}"
        row = got_sc[key]
        assert sorted(row["picks"]) == exp["picks"], f"{scenario}@{key}: expected {exp['picks']}, got {row['picks']}"
        assert float(row["spent_exalted"]) == pytest.approx(exp["spent_exalted"], abs=0.05)
        assert int(row["gold_fee"]) == int(exp["gold_fee"])
        assert float(row["effective_dps"]) == pytest.approx(exp["effective_dps"], rel=0.01)
        assert float(row["total_ehp"]) == pytest.approx(exp["total_ehp"], rel=0.01)


def test_day3_hate_scratch_regression_caught(ground_truth: dict) -> None:
    got = float(_load()["day3_hate_scratch_dps_delta"])
    exp = float(ground_truth["wand_delta"])
    assert got < 0, f"Expected negative DPS delta when equipping Day-2 wand on Day-3, got {got}"
    assert got == pytest.approx(exp, rel=0.02)
