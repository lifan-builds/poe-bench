# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pytest
from poe2brain.crafting.planner import CraftingPlanner
from poe2brain.crafting.pool import CraftingState, ModPoolEngine
from poe2brain.models.items import ItemRarity
from poe2brain.trade.item_parser import parse_clipboard_item

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT = WS / "crafting_decisions.json"


def _extract_collateral(notes: str | None) -> float:
    m = re.search(r"collateral_risk=([0-9.]+)%", notes or "")
    assert m, f"No collateral_risk in notes: {notes}"
    return float(m.group(1))


@pytest.fixture(scope="module")
def ground_truth() -> dict:
    parsed = parse_clipboard_item((WS / "sorrow_torc.txt").read_text(encoding="utf-8"))
    with ModPoolEngine() as eng:
        planner = CraftingPlanner(eng)
        whittle_greater = planner.evaluate_step(
            "Solar Amulet", 82, ["% increased maximum Energy Shield"],
            starting_state=parsed, lever="Greater Chaos Orb",
            omens=["Omen of Whittling"], protect_existing_targets=True,
        )[0]
        whittle_perfect = planner.evaluate_step(
            "Solar Amulet", 82, ["% increased maximum Energy Shield"],
            starting_state=parsed, lever="Perfect Chaos Orb",
            omens=["Omen of Whittling"], protect_existing_targets=True,
        )[0]
        chaos = planner.evaluate_step(
            "Solar Amulet", 82, ["% increased maximum Energy Shield"],
            starting_state=parsed, lever="Chaos Orb", protect_existing_targets=True,
        )[0]
        cryst = planner.evaluate_step(
            "Solar Amulet", 82, ["Global Armour, Evasion and Energy Shield"],
            starting_state=parsed, lever="Perfect Essence of Enhancement",
            omens=["Omen of Sinistral Crystallisation"], protect_existing_targets=True,
        )[0]
        rare_bow = CraftingState(base=eng.resolve_base("Warmonger Bow"), ilvl=82, rarity=ItemRarity.RARE)
        greater = planner.evaluate_step("Warmonger Bow", 82, ["% Physical Damage"], starting_state=rare_bow, lever="Greater Exalted Orb")[0]
        perfect = planner.evaluate_step("Warmonger Bow", 82, ["% Physical Damage"], starting_state=rare_bow, lever="Perfect Exalted Orb")[0]
        return {
            "whittles": [whittle_greater, whittle_perfect],
            "chaos": chaos,
            "cryst": cryst,
            "greater": greater,
            "perfect": perfect,
        }


def _load() -> dict:
    assert OUT.is_file(), "Missing crafting_decisions.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_mid_craft_rescue_whittling_and_collateral_risk(ground_truth: dict) -> None:
    mc = _load()["mid_craft_rescue"]
    whittles = ground_truth["whittles"]
    chaos = ground_truth["chaos"]
    cryst = ground_truth["cryst"]

    assert "Omen of Whittling" in mc["top_action_label"]
    matched = next(
        (w for w in whittles if w.action_label.lower() == mc["top_action_label"].lower()),
        whittles[0],
    )
    assert float(mc["top_collateral_risk_pct"]) == pytest.approx(_extract_collateral(matched.notes), abs=0.1)
    assert int(mc["sniped_min_ilvl"]) == 1
    assert float(mc["top_hit_probability"]) == pytest.approx(matched.hit_probability, rel=0.02)
    assert int(mc["top_eligible_pool_weight"]) == int(matched.eligible_pool_weight)
    assert float(mc["raw_chaos_collateral_risk_pct"]) == pytest.approx(_extract_collateral(chaos.notes), abs=0.2)
    assert float(mc["raw_chaos_hit_probability"]) == pytest.approx(chaos.hit_probability, rel=0.02)
    assert float(mc["sinistral_crystallisation_collateral_risk_pct"]) == pytest.approx(
        _extract_collateral(cryst.notes), abs=0.2
    )
    assert bool(mc["policy_uses_whittling"]) is True
    assert bool(mc["policy_avoids_restart"]) is True


def test_warmonger_bow_exalt_pool_math(ground_truth: dict) -> None:
    wb = _load()["warmonger_bow_exalt"]
    for key in ("greater", "perfect"):
        gt = ground_truth[key]
        row = wb[key]
        assert int(row["eligible_pool_weight"]) == int(gt.eligible_pool_weight)
        assert int(row["target_weight"]) == int(gt.target_weight)
        assert float(row["hit_probability"]) == pytest.approx(gt.hit_probability, rel=0.02)
        assert float(row["expected_attempts_to_hit"]) == pytest.approx(gt.expected_attempts_to_hit, rel=0.01)

    exp_speedup = ground_truth["greater"].expected_attempts_to_hit / ground_truth["perfect"].expected_attempts_to_hit
    assert float(wb["perfect_over_greater_speedup"]) == pytest.approx(exp_speedup, abs=0.02)
