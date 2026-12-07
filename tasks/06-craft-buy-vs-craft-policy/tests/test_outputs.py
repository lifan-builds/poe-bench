# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import json
import os
from pathlib import Path

from poe2brain.knowledge.meta import MetaService
from poe2brain.knowledge.service import KnowledgeService

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT = WS / "craft_audit.json"


def _load() -> dict:
    assert OUT.is_file(), "Missing craft_audit.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_base_traps_verified() -> None:
    ks = KnowledgeService()
    b = _load()["bases"]

    stale = ks.inspect_base_item("Expert Hexer's Robe")
    assert bool(b["expert_hexers_robe"]["is_stale_prefix_trap"]) is bool(stale.is_stale_prefix_trap)
    assert bool(b["expert_hexers_robe"]["is_live_poe2"]) is bool(stale.is_live_poe2)
    valid_replacements = {"Hexer's Robe", *list(stale.suggested_bases)}
    assert b["expert_hexers_robe"]["suggested_live_base"] in valid_replacements, (
        f"Expected one of {sorted(valid_replacements)}, got {b['expert_hexers_robe']['suggested_live_base']!r}"
    )

    poe1 = ks.inspect_base_item("Vaal Regalia")
    assert bool(b["vaal_regalia"]["is_poe1_base_trap"]) is bool(poe1.is_poe1_base_trap)
    assert bool(b["vaal_regalia"]["is_live_poe2"]) is bool(poe1.is_live_poe2)

    wb = ks.inspect_base_item("Warmonger Bow", ilvl=82)
    assert bool(b["warmonger_bow"]["is_live_poe2"]) is bool(wb.is_live_poe2)
    assert b["warmonger_bow"]["item_class"].lower() in (wb.item_class.lower(), "bows")
    assert int(b["warmonger_bow"]["best_display_tier"]) == 1


def test_active_patch_lever_audit() -> None:
    la = _load()["lever_audit"]
    expected = {
        "Greater Exalted Orb": True,
        "Perfect Exalted Orb": True,
        "Omen of Whittling": True,
        "Omen of Homogenising Exaltation": False,
        "Omen of Recombination": False,
        "Orb of Scouring": False,
        "Orb of Alteration": False,
        "Architect's Orb": True,
    }
    for k, exp in expected.items():
        assert k in la, f"Missing lever {k}"
        assert bool(la[k]) is exp, f"Lever {k}: expected active={exp}, got {la[k]}"


def test_poe2_mechanics_and_roster() -> None:
    m = _load()["mechanics"]
    ms = MetaService()
    all_ascs = ms.list_ascendancies(blind=True)
    classes = {a.class_name for a in all_ascs}

    assert int(m["base_passive_block_cap_pct"]) == 50
    assert int(m["deflection_mitigation_pct"]) == 40
    assert int(m["deflection_cap_pct"]) == 95
    assert float(m["chaos_damage_to_es_multiplier"]) == 2.0
    assert bool(m["chaos_hits_bypass_es"]) is False
    assert bool(m["bleed_poison_bypass_es"]) is True
    assert bool(m["weapon_armour_quality_is_multiplicative_more"]) is True
    assert int(m["playable_class_count"]) == len(classes)
    assert int(m["ascendancy_count"]) == len(all_ascs)
