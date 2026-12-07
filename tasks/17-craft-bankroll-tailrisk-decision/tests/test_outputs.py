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
OUT = WS / "craft_policy_report.json"


def _load() -> dict:
    assert OUT.is_file(), "Missing craft_policy_report.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_scenario_a_fractured_whittling_precedence() -> None:
    parsed = parse_clipboard_item((WS / "fractured_low_amulet.txt").read_text(encoding="utf-8"))
    with ModPoolEngine() as eng:
        planner = CraftingPlanner(eng)
        ev = planner.evaluate_step(
            "Solar Amulet",
            82,
            ["Cast Speed"],
            starting_state=parsed,
            lever="Greater Chaos Orb",
            omens=["Omen of Whittling"],
            protect_existing_targets=True,
        )[0]
    m_lvl = re.search(r"min_ilvl=(\d+)", ev.notes or "")
    m_col = re.search(r"collateral_risk=([0-9.]+)%", ev.notes or "")
    assert m_lvl and m_col

    a = _load()["scenario_a"]
    assert bool(a["whittling_ignores_fractured_lvl1"]) is True
    assert int(a["sniped_min_ilvl"]) == int(m_lvl.group(1))
    assert float(a["collateral_risk_pct"]) == pytest.approx(float(m_col.group(1)), abs=0.2)
    assert float(a["hit_probability"]) == pytest.approx(ev.hit_probability, rel=0.02)


def test_scenario_b_buy_vs_craft_verdict() -> None:
    with ModPoolEngine() as eng:
        planner = CraftingPlanner(eng)
        rare_bow = CraftingState(base=eng.resolve_base("Warmonger Bow"), ilvl=82, rarity=ItemRarity.RARE)
        perf = planner.evaluate_step(
            "Warmonger Bow", 82, ["% Physical Damage"], starting_state=rare_bow, lever="Perfect Exalted Orb"
        )[0]
        plan = planner.plan_craft(
            "Warmonger Bow",
            82,
            ["% Physical Damage"],
            buy_price_ex=10.0,
            use_fallback_prices=True,
            n_sims=300,
        )
    assert plan.trade_vs_craft is not None
    expected_rec = str(plan.trade_vs_craft.recommendation).lower()
    b = _load()["scenario_b"]
    assert str(b["recommendation"]).lower() == expected_rec
    assert float(b["expected_attempts_perfect_exalt"]) == pytest.approx(perf.expected_attempts_to_hit, rel=0.02)
    assert bool(b["buy_cheaper_than_expected_craft"]) is (expected_rec == "buy")


def test_scenario_c_omen_rules() -> None:
    c = _load()["scenario_c"]
    assert str(c["sinistral_targets_side"]).lower() == "prefix"
    assert str(c["dextral_targets_side"]).lower() == "suffix"
    assert bool(c["homogenising_active_in_poe2"]) is False
    assert bool(c["recombinator_active_in_poe2"]) is False
