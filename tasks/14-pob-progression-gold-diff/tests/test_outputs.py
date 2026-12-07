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
OUT = WS / "progression_report.json"


@pytest.fixture(scope="module")
def ground_truth() -> dict:
    h = hashlib.sha256()
    h.update(getattr(poe2brain, "__version__", "0").encode())
    for fn in ("oracle_day2.xml", "oracle_day3.xml"):
        h.update((WS / fn).read_bytes())
    cache = Path(tempfile.gettempdir()) / f"poebench_gt_14_{h.hexdigest()[:16]}.json"
    if cache.is_file():
        return json.loads(cache.read_text(encoding="utf-8"))

    importlib.import_module("poe2brain.knowledge")
    from poe2brain.pob import BuildService

    svc = BuildService()
    try:
        svc.load_build((WS / "oracle_day2.xml").read_text(encoding="utf-8"), slot="gt_d2")
        svc.load_build((WS / "oracle_day3.xml").read_text(encoding="utf-8"), slot="gt_d3")
        cmp = svc.compare_slots(slot_a="gt_d2", slot_b="gt_d3", dewater=True)
        cb_es = svc.explain_calc("EnergyShield", slot="gt_d3")
        cb_dps = svc.explain_calc("FullDPS", slot="gt_d3")
        re_est = cmp.respec_estimate
        data = {
            "level_delta": int(cmp.level_delta),
            "effective_dps_before": cmp.effective_dps_before,
            "effective_dps_after": cmp.effective_dps_after,
            "effective_dps_pct": cmp.effective_dps_pct,
            "total_ehp_before": cmp.total_ehp_before,
            "total_ehp_after": cmp.total_ehp_after,
            "total_ehp_pct": cmp.total_ehp_pct,
            "added_uniques": sorted(cmp.added_uniques),
            "removed_uniques": sorted(cmp.removed_uniques),
            "added_notables": sorted(cmp.added_notables),
            "removed_notables": sorted(cmp.removed_notables),
            "passive_nodes_added_count": int(cmp.passive_nodes_added_count),
            "passive_nodes_removed_count": int(cmp.passive_nodes_removed_count),
            "respec_regular_nodes": int(re_est.refunded_passive_points),
            "respec_ascendancy_nodes": int(re_est.refunded_ascendancy_points),
            "respec_total_gold": int(re_est.total_gold_cost),
            "day3_es_modifier_count": int(cb_es.modifier_count_total),
            "day3_calc_active_skill": cb_dps.active_skill_name,
        }
        cache.write_text(json.dumps(data), encoding="utf-8")
        return data
    finally:
        svc.close()


def _load() -> dict:
    assert OUT.is_file(), "Missing progression_report.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_dps_ehp_and_level_deltas(ground_truth: dict) -> None:
    d = _load()
    assert int(d["level_delta"]) == ground_truth["level_delta"]
    assert float(d["effective_dps_before"]) == pytest.approx(ground_truth["effective_dps_before"], rel=0.01)
    assert float(d["effective_dps_after"]) == pytest.approx(ground_truth["effective_dps_after"], rel=0.01)
    assert float(d["effective_dps_pct"]) == pytest.approx(ground_truth["effective_dps_pct"], abs=0.8)
    assert float(d["total_ehp_before"]) == pytest.approx(ground_truth["total_ehp_before"], rel=0.01)
    assert float(d["total_ehp_after"]) == pytest.approx(ground_truth["total_ehp_after"], rel=0.01)
    assert float(d["total_ehp_pct"]) == pytest.approx(ground_truth["total_ehp_pct"], abs=0.8)


def test_uniques_notables_and_gold_respec(ground_truth: dict) -> None:
    d = _load()
    assert sorted(d["added_uniques"]) == ground_truth["added_uniques"]
    assert sorted(d["removed_uniques"]) == ground_truth["removed_uniques"]
    assert sorted(d["added_notables"]) == ground_truth["added_notables"]
    assert sorted(d["removed_notables"]) == ground_truth["removed_notables"]
    assert int(d["passive_nodes_added_count"]) == ground_truth["passive_nodes_added_count"]
    assert int(d["passive_nodes_removed_count"]) == ground_truth["passive_nodes_removed_count"]
    assert int(d["respec_regular_nodes"]) == ground_truth["respec_regular_nodes"]
    assert int(d["respec_ascendancy_nodes"]) == ground_truth["respec_ascendancy_nodes"]
    assert int(d["respec_total_gold"]) == ground_truth["respec_total_gold"]


def test_day3_calc_breakdown(ground_truth: dict) -> None:
    d = _load()
    assert int(d["day3_es_modifier_count"]) == ground_truth["day3_es_modifier_count"]
    assert d["day3_calc_active_skill"] == ground_truth["day3_calc_active_skill"]
