# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import json
import os
import xml.etree.ElementTree as ET
from pathlib import Path

import poe2brain.knowledge  # noqa: F401
import pytest
from poe2brain.pob import BuildService

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT_JSON = WS / "swap_result.json"
OUT_XML = WS / "upgraded_build.xml"


@pytest.fixture(scope="module")
def ground_truth() -> dict:
    svc = BuildService()
    try:
        svc.load_build((WS / "amazon_ice_shot.xml").read_text(encoding="utf-8"), slot="gt_base")
        rep = svc.rank_support_gems(slot="gt_base", best_swap=True, dewater=True, top_n=10)
        return {"rep": rep}
    finally:
        svc.close()


def test_deliverables_exist() -> None:
    assert OUT_JSON.is_file(), "Missing swap_result.json"
    assert OUT_XML.is_file(), "Missing upgraded_build.xml"


def test_swap_json_matches_engine(ground_truth: dict) -> None:
    data = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    rep = ground_truth["rep"]
    top = rep.candidates[0]
    ef = next(c for c in rep.candidates if c.name == "Elemental Focus")

    assert data["active_skill"] == rep.active_skill_label
    assert data["replaced_gem"] == top.replaces_gem
    assert data["top_candidate_gem"] == top.name
    assert data["top_candidate_gem_id"] == top.gem_id
    assert float(data["dps_before"]) == pytest.approx(top.dps_before, rel=0.01)
    assert float(data["dps_after"]) == pytest.approx(top.dps_after, rel=0.01)
    assert float(data["dps_pct"]) == pytest.approx(top.dps_pct, abs=0.5)
    assert bool(data["top_attributes_met_after"]) is bool(top.attributes_met_after)
    assert float(data["elemental_focus_dps_pct"]) == pytest.approx(ef.dps_pct, abs=0.5)
    assert bool(data["elemental_focus_attributes_met"]) is bool(ef.attributes_met_after)


def test_upgraded_xml_legal_six_link_and_live_pob2_recalc(ground_truth: dict) -> None:
    rep = ground_truth["rep"]
    top = rep.candidates[0]
    xml_text = OUT_XML.read_text(encoding="utf-8")
    root = ET.fromstring(xml_text)

    ice_group = None
    for sk in root.findall(".//Skills/SkillSet/Skill"):
        names = [g.attrib.get("nameSpec", "") for g in sk.findall("Gem")]
        if "Ice Shot" in names:
            ice_group = sk
            break
    assert ice_group is not None, "Ice Shot skill group missing from upgraded_build.xml"
    enabled_gems = [g.attrib.get("nameSpec", "") for g in ice_group.findall("Gem") if g.attrib.get("enabled", "true") == "true"]
    assert len(enabled_gems) == 6, f"Expected legal 6-link (1 active + 5 supports), got {len(enabled_gems)}: {enabled_gems}"
    assert top.name in enabled_gems, f"Expected winning support {top.name} in {enabled_gems}"
    assert top.replaces_gem not in enabled_gems, f"Old weakest support {top.replaces_gem} still present"

    svc = BuildService()
    try:
        st = svc.load_build(xml_text, slot="verify_upgraded")
        assert st.attributes_met is True
        aud = svc.audit_build(slot="verify_upgraded")
        sus_dps = aud.sustainable_pinnacle_stats.effective_dps
        assert sus_dps == pytest.approx(top.dps_after, rel=0.02)
        data = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        assert float(data["verified_upgraded_sustainable_dps"]) == pytest.approx(sus_dps, rel=0.02)
    finally:
        svc.close()
