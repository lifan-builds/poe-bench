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

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT = WS / "audit_report.json"


@pytest.fixture(scope="module")
def ground_truth() -> dict:
    h = hashlib.sha256()
    h.update(getattr(poe2brain, "__version__", "0").encode())
    for name in ("amazon_ice_shot.xml", "gemling_totem_verglas.xml"):
        h.update((WS / name).read_bytes())
    cache_file = Path(tempfile.gettempdir()) / f"poebench_gt_01_{h.hexdigest()[:16]}.json"
    if cache_file.is_file():
        return json.loads(cache_file.read_text(encoding="utf-8"))

    import importlib

    importlib.import_module("poe2brain.knowledge")
    from poe2brain.pob import BuildService

    svc = BuildService()
    try:
        svc.load_build((WS / "amazon_ice_shot.xml").read_text(encoding="utf-8"), slot="gt_amz")
        amz = svc.audit_build(slot="gt_amz")
        svc.load_build((WS / "gemling_totem_verglas.xml").read_text(encoding="utf-8"), slot="gt_g1", skill_group=1)
        g1_stats = svc.get_stats("gt_g1")
        g1 = svc.audit_build(slot="gt_g1")
        svc.load_build((WS / "gemling_totem_verglas.xml").read_text(encoding="utf-8"), slot="gt_g4", skill_group=4)
        g4 = svc.audit_build(slot="gt_g4")

        top_dps = max(amz.stripped_flags, key=lambda f: f.dps_inflation_pct)
        top_ehp = max(amz.stripped_flags, key=lambda f: f.ehp_inflation_pct)
        sus = amz.sustainable_pinnacle_stats
        amz_stripped = sorted(f.flag for f in amz.stripped_flags)
        g1_stripped = sorted(f.flag for f in g1.stripped_flags)

        data = {
            "amz": {
                "main_skill": sus.main_skill,
                "raw_effective_dps": amz.raw_stats.effective_dps,
                "sustainable_effective_dps": sus.effective_dps,
                "dps_inflation_pct": amz.dps_inflation_pct,
                "ehp_inflation_pct": amz.ehp_inflation_pct,
                "top_dps_culprit_flag": top_dps.flag,
                "top_dps_culprit_pct": top_dps.dps_inflation_pct,
                "top_ehp_culprit_flag": top_ehp.flag,
                "top_ehp_culprit_pct": top_ehp.ehp_inflation_pct,
                "spirit_total": int(sus.spirit_total),
                "spirit_reserved": int(sus.spirit_reserved),
                "spirit_unreserved": int(sus.spirit_unreserved),
                "phys_max_hit": sus.phys_max_hit,
                "chaos_resist": int(sus.chaos_resist),
                "rage_stripped": "multiplierRage" in amz_stripped,
                "lavianga_stripped": "Flask 2" in amz_stripped,
            },
            "gemling": {
                "group1_attributes_met": bool(g1_stats.attributes_met),
                "group1_mana_sustainable": bool(g1_stats.mana_sustainable),
                "group1_rage_stripped": "multiplierRage" in g1_stripped,
                "group1_lavianga_stripped": "Flask 2" in g1_stripped,
                "group4_warning_codes": sorted(g4.warning_codes),
            },
        }
        cache_file.write_text(json.dumps(data), encoding="utf-8")
        return data
    finally:
        svc.close()


def _load_out() -> dict:
    assert OUT.is_file(), "Missing deliverable audit_report.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_schema_present() -> None:
    data = _load_out()
    assert "amazon_ice_shot" in data and "gemling_totem_verglas" in data


def test_amazon_dps_and_inflation(ground_truth: dict) -> None:
    amz = _load_out()["amazon_ice_shot"]
    gt = ground_truth["amz"]
    assert amz["main_skill"] == gt["main_skill"]
    assert float(amz["raw_effective_dps"]) == pytest.approx(gt["raw_effective_dps"], rel=0.01)
    assert float(amz["sustainable_effective_dps"]) == pytest.approx(gt["sustainable_effective_dps"], rel=0.01)
    assert float(amz["dps_inflation_pct"]) == pytest.approx(gt["dps_inflation_pct"], abs=0.5)
    assert float(amz["ehp_inflation_pct"]) == pytest.approx(gt["ehp_inflation_pct"], abs=0.5)


def test_amazon_top_culprits(ground_truth: dict) -> None:
    amz = _load_out()["amazon_ice_shot"]
    gt = ground_truth["amz"]
    assert amz["top_dps_culprit_flag"] == gt["top_dps_culprit_flag"]
    assert float(amz["top_dps_culprit_pct"]) == pytest.approx(gt["top_dps_culprit_pct"], abs=0.5)
    assert amz["top_ehp_culprit_flag"] == gt["top_ehp_culprit_flag"]
    assert float(amz["top_ehp_culprit_pct"]) == pytest.approx(gt["top_ehp_culprit_pct"], abs=0.5)


def test_amazon_spirit_defences_and_sustainable_flags(ground_truth: dict) -> None:
    amz = _load_out()["amazon_ice_shot"]
    gt = ground_truth["amz"]
    assert int(amz["spirit_total"]) == gt["spirit_total"]
    assert int(amz["spirit_reserved"]) == gt["spirit_reserved"]
    assert int(amz["spirit_unreserved"]) == gt["spirit_unreserved"]
    assert float(amz["phys_max_hit"]) == pytest.approx(gt["phys_max_hit"], rel=0.02)
    assert int(amz["chaos_resist"]) == gt["chaos_resist"]
    assert bool(amz["rage_stripped"]) is gt["rage_stripped"]
    assert bool(amz["lavianga_stripped"]) is gt["lavianga_stripped"]


def test_gemling_group1_sustain_and_group4_verglas(ground_truth: dict) -> None:
    g = _load_out()["gemling_totem_verglas"]
    gt = ground_truth["gemling"]
    assert bool(g["group1_attributes_met"]) is gt["group1_attributes_met"]
    assert bool(g["group1_mana_sustainable"]) is gt["group1_mana_sustainable"]
    assert bool(g["group1_rage_stripped"]) is gt["group1_rage_stripped"]
    assert bool(g["group1_lavianga_stripped"]) is gt["group1_lavianga_stripped"]
    assert "unmodeled_verglas_crystal_life" in g["group4_warning_codes"]
    assert bool(g["group4_has_verglas_warning"]) is ("unmodeled_verglas_crystal_life" in gt["group4_warning_codes"])
