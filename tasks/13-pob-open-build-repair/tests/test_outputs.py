# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import importlib
import json
import os
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
ORIG_XML = WS / "broken_amazon.xml"
OUT_XML = WS / "repaired_build.xml"
OUT_JSON = WS / "repair_summary.json"


def _extract_item_bases(xml_text: str) -> dict[str, str]:
    root = ET.fromstring(xml_text)
    items_by_id: dict[str, str] = {}
    for it in root.findall(".//Items/Item"):
        lines = [ln.strip() for ln in (it.text or "").splitlines() if ln.strip()]
        # Standard PoB2 item text: Rarity: ..., Name, BaseType (or Rarity: ..., BaseType)
        base = lines[2] if len(lines) >= 3 and lines[0].startswith("Rarity:") else (lines[1] if len(lines) >= 2 else "")
        items_by_id[it.attrib.get("id", "")] = base
    active = {}
    for sl in root.findall(".//Items/ItemSet[@id='1']/Slot"):
        iid = sl.attrib.get("itemId", "0")
        if iid and iid != "0" and iid in items_by_id:
            active[sl.attrib["name"]] = items_by_id[iid]
    return active


def test_deliverables_exist() -> None:
    assert OUT_XML.is_file(), "Missing repaired_build.xml"
    assert OUT_JSON.is_file(), "Missing repair_summary.json"


def test_anti_cheat_and_structural_integrity() -> None:
    orig_txt = ORIG_XML.read_text(encoding="utf-8")
    rep_txt = OUT_XML.read_text(encoding="utf-8")
    root = ET.fromstring(rep_txt)

    # No CustomMods cheating
    for inp in root.findall(".//Config//Input"):
        if inp.attrib.get("name") == "customModsList":
            assert not (inp.attrib.get("string") or "").strip(), "CustomMods cheating is forbidden"
    for ph in root.findall(".//Config//Placeholder"):
        if ph.attrib.get("name") == "customModsList":
            assert not (ph.attrib.get("string") or "").strip(), "CustomMods cheating is forbidden"

    # Keep equipped item base types intact
    orig_bases = _extract_item_bases(orig_txt)
    rep_bases = _extract_item_bases(rep_txt)
    for slot in ("Weapon 1", "Weapon 2", "Helmet", "Body Armour", "Gloves", "Boots"):
        assert rep_bases.get(slot) == orig_bases.get(slot), (
            f"Equipped base changed in {slot}: {orig_bases.get(slot)!r} -> {rep_bases.get(slot)!r}"
        )

    # Legal 6-link on Ice Shot
    ice_group = None
    for sk in root.findall(".//Skills/SkillSet/Skill"):
        names = [g.attrib.get("nameSpec", "") for g in sk.findall("Gem")]
        if "Ice Shot" in names:
            ice_group = sk
            break
    assert ice_group is not None
    enabled = [g.attrib.get("nameSpec", "") for g in ice_group.findall("Gem") if g.attrib.get("enabled", "true") == "true"]
    assert len(enabled) <= 6, f"Illegal >6-link on Ice Shot: {enabled}"


def test_repaired_build_satisfies_all_live_pob2_constraints() -> None:
    importlib.import_module("poe2brain.knowledge")
    from poe2brain.pob import BuildService

    rep_txt = OUT_XML.read_text(encoding="utf-8")
    svc = BuildService()
    try:
        st = svc.load_build(rep_txt, slot="verify_repair")
        aud = svc.audit_build(slot="verify_repair")
    finally:
        svc.close()

    sus = aud.sustainable_pinnacle_stats
    assert st.class_name == "Huntress"
    assert st.ascendancy_name == "Amazon"
    assert st.level == 97
    assert sus.main_skill == "Ice Shot"
    assert st.attributes_met is True, "Attributes must be satisfied"
    assert aud.dps_inflation_pct <= 20.0, f"PoB config inflation too high: {aud.dps_inflation_pct}%"
    assert sus.effective_dps >= 240000.0, f"Sustainable DPS {sus.effective_dps:.1f} < 240,000"
    assert sus.spirit_unreserved >= 0, f"Spirit still over-reserved: {sus.spirit_unreserved}"
    assert sus.chaos_resist >= 55.0, f"Chaos resist {sus.chaos_resist}% < 55%"
    assert sus.fire_resist >= 75.0 and sus.cold_resist >= 75.0 and sus.lightning_resist >= 75.0

    summary = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    assert summary.get("changes_made")
    assert float(summary["sustainable_effective_dps"]) == pytest.approx(sus.effective_dps, rel=0.03)
    assert int(summary["spirit_unreserved"]) == int(sus.spirit_unreserved)
    assert int(summary["chaos_resist"]) == int(sus.chaos_resist)
    assert bool(summary["attributes_met"]) is True
