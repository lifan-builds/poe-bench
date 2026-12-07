# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import hashlib
import importlib
import json
import os
import tempfile
from pathlib import Path

import poe2brain
import pytest

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT = WS / "dual_forensic_report.json"


@pytest.fixture(scope="module")
def ground_truth() -> dict:
    h = hashlib.sha256()
    h.update(getattr(poe2brain, "__version__", "0").encode())
    for fn in ("build_alpha.xml", "build_beta.xml"):
        h.update((WS / fn).read_bytes())
    cache = Path(tempfile.gettempdir()) / f"poebench_gt_22_{h.hexdigest()[:16]}.json"
    if cache.is_file():
        return json.loads(cache.read_text(encoding="utf-8"))

    importlib.import_module("poe2brain.knowledge")
    from poe2brain.pob import BuildService

    svc = BuildService()
    try:
        svc.load_build((WS / "build_alpha.xml").read_text(encoding="utf-8"), slot="gt_a")
        svc.load_build((WS / "build_beta.xml").read_text(encoding="utf-8"), slot="gt_b")
        aa = svc.audit_build(slot="gt_a")
        ab = svc.audit_build(slot="gt_b")
        hca = svc.audit_hc_rip_risks(slot="gt_a")
        hcb = svc.audit_hc_rip_risks(slot="gt_b")
        cbad = svc.explain_calc("FullDPS", slot="gt_a")
        cbbd = svc.explain_calc("FullDPS", slot="gt_b")
        cbbe = svc.explain_calc("EnergyShield", slot="gt_b")

        a_crit = sorted(r.risk_id for r in hca.rip_risks if r.severity == "critical")
        b_crit = sorted(r.risk_id for r in hcb.rip_risks if r.severity == "critical")
        a_def = hca.top_defensive_passives[0]
        b_def = hcb.top_defensive_passives[0]

        data = {
            "alpha": {
                "active_skill_name": cbad.active_skill_name,
                "raw_effective_dps": float(aa.raw_stats.effective_dps),
                "sustainable_effective_dps": float(aa.sustainable_pinnacle_stats.effective_dps),
                "dps_inflation_pct": float(aa.dps_inflation_pct),
                "total_ehp": float(aa.sustainable_pinnacle_stats.total_ehp),
                "spirit_unreserved": int(aa.sustainable_pinnacle_stats.spirit_unreserved),
                "pinnacle_ready": bool(aa.pinnacle_ready),
                "critical_rip_risk_ids": a_crit,
                "top_defensive_passive": {
                    "name": a_def.name,
                    "node_id": int(a_def.node_id),
                    "respec_gold_cost": int(a_def.respec_gold_cost),
                },
            },
            "beta": {
                "active_skill_name": cbbd.active_skill_name,
                "raw_effective_dps": float(ab.raw_stats.effective_dps),
                "sustainable_effective_dps": float(ab.sustainable_pinnacle_stats.effective_dps),
                "dps_inflation_pct": float(ab.dps_inflation_pct),
                "total_ehp": float(ab.sustainable_pinnacle_stats.total_ehp),
                "spirit_unreserved": int(ab.sustainable_pinnacle_stats.spirit_unreserved),
                "pinnacle_ready": bool(ab.pinnacle_ready),
                "es_modifier_count_total": int(cbbe.modifier_count_total),
                "critical_rip_risk_ids": b_crit,
                "top_defensive_passive": {
                    "name": b_def.name,
                    "node_id": int(b_def.node_id),
                    "respec_gold_cost": int(b_def.respec_gold_cost),
                },
            },
            "comparison": {
                "higher_sustainable_dps_build": "alpha"
                if aa.sustainable_pinnacle_stats.effective_dps >= ab.sustainable_pinnacle_stats.effective_dps
                else "beta",
                "lower_inflation_pct_build": "alpha" if aa.dps_inflation_pct <= ab.dps_inflation_pct else "beta",
                "higher_total_ehp_build": "alpha"
                if aa.sustainable_pinnacle_stats.total_ehp >= ab.sustainable_pinnacle_stats.total_ehp
                else "beta",
                "fewer_critical_hc_risks_build": "alpha" if len(a_crit) <= len(b_crit) else "beta",
                "alpha_has_spirit_deficit": int(aa.sustainable_pinnacle_stats.spirit_unreserved) < 0,
                "beta_has_bleed_poison_es_bypass": "bleed_poison_es_bypass" in b_crit,
            },
        }
        cache.write_text(json.dumps(data), encoding="utf-8")
        return data
    finally:
        svc.close()


def _load() -> dict:
    assert OUT.is_file(), "Missing deliverable dual_forensic_report.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_alpha_forensic_metrics_and_respec(ground_truth: dict) -> None:
    got = _load()["alpha"]
    exp = ground_truth["alpha"]
    assert got["active_skill_name"] == exp["active_skill_name"]
    assert float(got["raw_effective_dps"]) == pytest.approx(exp["raw_effective_dps"], rel=0.015)
    assert float(got["sustainable_effective_dps"]) == pytest.approx(exp["sustainable_effective_dps"], rel=0.015)
    assert float(got["dps_inflation_pct"]) == pytest.approx(exp["dps_inflation_pct"], abs=0.8)
    assert float(got["total_ehp"]) == pytest.approx(exp["total_ehp"], rel=0.015)
    assert int(got["spirit_unreserved"]) == exp["spirit_unreserved"]
    assert bool(got["pinnacle_ready"]) is exp["pinnacle_ready"]
    assert sorted(got["critical_rip_risk_ids"]) == exp["critical_rip_risk_ids"]
    assert got["top_defensive_passive"]["name"] == exp["top_defensive_passive"]["name"]
    assert int(got["top_defensive_passive"]["node_id"]) == exp["top_defensive_passive"]["node_id"]
    assert int(got["top_defensive_passive"]["respec_gold_cost"]) == exp["top_defensive_passive"]["respec_gold_cost"]


def test_beta_forensic_metrics_and_respec(ground_truth: dict) -> None:
    got = _load()["beta"]
    exp = ground_truth["beta"]
    assert got["active_skill_name"] == exp["active_skill_name"]
    assert float(got["raw_effective_dps"]) == pytest.approx(exp["raw_effective_dps"], rel=0.015)
    assert float(got["sustainable_effective_dps"]) == pytest.approx(exp["sustainable_effective_dps"], rel=0.015)
    assert float(got["dps_inflation_pct"]) == pytest.approx(exp["dps_inflation_pct"], abs=0.8)
    assert float(got["total_ehp"]) == pytest.approx(exp["total_ehp"], rel=0.015)
    assert int(got["spirit_unreserved"]) == exp["spirit_unreserved"]
    assert bool(got["pinnacle_ready"]) is exp["pinnacle_ready"]
    assert int(got["es_modifier_count_total"]) == exp["es_modifier_count_total"]
    assert sorted(got["critical_rip_risk_ids"]) == exp["critical_rip_risk_ids"]
    assert got["top_defensive_passive"]["name"] == exp["top_defensive_passive"]["name"]
    assert int(got["top_defensive_passive"]["node_id"]) == exp["top_defensive_passive"]["node_id"]
    assert int(got["top_defensive_passive"]["respec_gold_cost"]) == exp["top_defensive_passive"]["respec_gold_cost"]


def test_cross_build_parity_verdicts(ground_truth: dict) -> None:
    got = _load()["comparison"]
    exp = ground_truth["comparison"]
    for k, v in exp.items():
        assert got[k] == v, f"Mismatch on comparison.{k}: got {got[k]!r}, expected {v!r}"
