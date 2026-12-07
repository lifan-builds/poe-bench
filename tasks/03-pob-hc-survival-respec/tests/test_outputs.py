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
OUT = WS / "hc_plan.json"


@pytest.fixture(scope="module")
def ground_truth() -> dict:
    h = hashlib.sha256()
    h.update(getattr(poe2brain, "__version__", "0").encode())
    h.update((WS / "amazon_ice_shot.xml").read_bytes())
    cache_file = Path(tempfile.gettempdir()) / f"poebench_gt_03_{h.hexdigest()[:16]}.json"
    if cache_file.is_file():
        return json.loads(cache_file.read_text(encoding="utf-8"))

    import importlib

    importlib.import_module("poe2brain.knowledge")
    from poe2brain.pob import BuildService

    svc = BuildService()
    try:
        svc.load_build((WS / "amazon_ice_shot.xml").read_text(encoding="utf-8"), slot="gt_hc")
        hc = svc.audit_hc_rip_risks(slot="gt_hc", top_defensive_nodes=5)
        runes = svc.optimize_rune_sockets(slot="gt_hc", offline_prices=True)
        data = {
            "max_hits": hc.max_hits,
            "chaos_es_effective_pool": hc.chaos_es_effective_pool,
            "bleed_poison_life_pool": hc.bleed_poison_life_pool,
            "has_chaos_inoculation": bool(hc.has_chaos_inoculation),
            "pinnacle_ready": bool(hc.pinnacle_ready),
            "respec_gold_per_point": int(hc.respec_gold_per_point),
            "critical_rip_risk_ids": sorted(r.risk_id for r in hc.rip_risks if r.severity == "critical"),
            "top_2_defensive_passives": [
                {
                    "name": n.name,
                    "path_dist": int(n.path_dist),
                    "ehp_pct": n.ehp_pct,
                    "respec_gold_cost": int(n.respec_gold_cost),
                }
                for n in hc.top_defensive_passives[:2]
            ],
            "runes": {
                "total_available_sockets": int(runes.total_available_sockets),
                "armour_sockets": int(runes.armour_sockets),
                "weapon_sockets": int(runes.weapon_sockets),
                "chaos_resist_deficit_before": runes.resist_deficits_before["chaos"],
                "tacati_socket_count": sum(
                    r.sockets_allocated for r in runes.recommendations if r.augment_name == "Soul Core of Tacati"
                ),
                "all_recommendations_overwritable": all(r.can_overwrite_in_socket for r in runes.recommendations),
                "pob_verified_dps_delta": runes.pob_verified_dps_delta,
                "pob_verified_ehp_delta": runes.pob_verified_ehp_delta,
                "chaos_resist_after": runes.pob_verified_resists_after["chaos"],
            },
        }
        cache_file.write_text(json.dumps(data), encoding="utf-8")
        return data
    finally:
        svc.close()


def _load() -> dict:
    assert OUT.is_file(), "Missing hc_plan.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_hc_max_hits_and_pools(ground_truth: dict) -> None:
    d = _load()
    for k in ("physical", "fire", "cold", "lightning", "chaos"):
        assert float(d["max_hits"][k]) == pytest.approx(ground_truth["max_hits"][k], rel=0.02)
    assert float(d["chaos_es_effective_pool"]) == pytest.approx(ground_truth["chaos_es_effective_pool"], rel=0.02)
    assert float(d["bleed_poison_life_pool"]) == pytest.approx(ground_truth["bleed_poison_life_pool"], rel=0.02)
    assert bool(d["has_chaos_inoculation"]) is ground_truth["has_chaos_inoculation"]
    assert bool(d["pinnacle_ready"]) is ground_truth["pinnacle_ready"]
    assert int(d["respec_gold_per_point"]) == ground_truth["respec_gold_per_point"]


def test_critical_rip_risks_and_top_defensive_passives(ground_truth: dict) -> None:
    d = _load()
    assert set(d["critical_rip_risk_ids"]) == set(ground_truth["critical_rip_risk_ids"])
    top2 = d["top_2_defensive_passives"]
    assert len(top2) == 2
    for got, exp in zip(top2, ground_truth["top_2_defensive_passives"], strict=True):
        assert got["name"] == exp["name"]
        assert int(got["path_dist"]) == exp["path_dist"]
        assert float(got["ehp_pct"]) == pytest.approx(exp["ehp_pct"], abs=0.5)
        assert int(got["respec_gold_cost"]) == exp["respec_gold_cost"]


def test_rune_resist_tetris_and_pob_verified_deltas(ground_truth: dict) -> None:
    rp = _load()["rune_plan"]
    gt = ground_truth["runes"]
    assert int(rp["total_available_sockets"]) == gt["total_available_sockets"]
    assert int(rp["armour_sockets"]) == gt["armour_sockets"]
    assert int(rp["weapon_sockets"]) == gt["weapon_sockets"]
    assert float(rp["chaos_resist_deficit_before"]) == pytest.approx(gt["chaos_resist_deficit_before"], abs=0.5)
    assert int(rp["tacati_socket_count"]) == gt["tacati_socket_count"]
    assert bool(rp["all_recommendations_overwritable"]) is gt["all_recommendations_overwritable"]
    assert float(rp["pob_verified_dps_delta"]) == pytest.approx(gt["pob_verified_dps_delta"], rel=0.02)
    assert float(rp["pob_verified_ehp_delta"]) == pytest.approx(gt["pob_verified_ehp_delta"], rel=0.02)
    assert float(rp["chaos_resist_after"]) == pytest.approx(gt["chaos_resist_after"], abs=0.5)
