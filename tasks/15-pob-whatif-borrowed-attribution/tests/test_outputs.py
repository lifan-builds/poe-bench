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
OUT = WS / "attribution_report.json"
SLOTS = ["Weapon 1", "Helmet", "Gloves", "Body Armour"]


@pytest.fixture(scope="module")
def ground_truth() -> dict:
    h = hashlib.sha256()
    h.update(getattr(poe2brain, "__version__", "0").encode())
    for fn in ("oracle_day2.xml", "oracle_day3.xml", "borrow_slots.json"):
        h.update((WS / fn).read_bytes())
    cache = Path(tempfile.gettempdir()) / f"poebench_gt_15_{h.hexdigest()[:16]}.json"
    if cache.is_file():
        return json.loads(cache.read_text(encoding="utf-8"))

    importlib.import_module("poe2brain.knowledge")
    from poe2brain.pob import BuildService

    svc = BuildService()
    try:
        svc.load_build((WS / "oracle_day2.xml").read_text(encoding="utf-8"), slot="gt_d2")
        svc.load_build((WS / "oracle_day3.xml").read_text(encoding="utf-8"), slot="gt_d3")
        wi = svc.what_if(slot="gt_d2", borrow_from_slot="gt_d3", borrow_slots=SLOTS)
        per_slot = {}
        for pa in wi.piece_attributions:
            # Match slot name inside label/slot field
            matched_slot = next((s for s in SLOTS if s.lower() in (pa.label or "").lower() or getattr(pa, "slot", None) == s), None)
            if matched_slot:
                per_slot[matched_slot] = {
                    "effective_dps_delta": pa.effective_dps_delta,
                    "total_ehp_delta": pa.total_ehp_delta,
                }
        top_dps = max(SLOTS, key=lambda s: per_slot[s]["effective_dps_delta"])
        top_ehp = max(SLOTS, key=lambda s: per_slot[s]["total_ehp_delta"])
        data = {
            "baseline_effective_dps": wi.baseline_stats.effective_dps,
            "baseline_total_ehp": wi.baseline_stats.total_ehp,
            "combined_effective_dps_delta": wi.effective_dps_delta,
            "combined_effective_dps_pct": wi.effective_dps_pct,
            "combined_total_ehp_delta": wi.total_ehp_delta,
            "interaction_effective_dps_delta": wi.interaction_effective_dps_delta,
            "rolled_back": bool(wi.rolled_back),
            "top_dps_slot": top_dps,
            "top_ehp_slot": top_ehp,
            "per_slot": per_slot,
        }
        cache.write_text(json.dumps(data), encoding="utf-8")
        return data
    finally:
        svc.close()


def _load() -> dict:
    assert OUT.is_file(), "Missing attribution_report.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_combined_whatif_and_rollback(ground_truth: dict) -> None:
    d = _load()
    assert float(d["baseline_effective_dps"]) == pytest.approx(ground_truth["baseline_effective_dps"], rel=0.01)
    assert float(d["baseline_total_ehp"]) == pytest.approx(ground_truth["baseline_total_ehp"], rel=0.01)
    assert float(d["combined_effective_dps_delta"]) == pytest.approx(ground_truth["combined_effective_dps_delta"], rel=0.02)
    assert float(d["combined_effective_dps_pct"]) == pytest.approx(ground_truth["combined_effective_dps_pct"], abs=1.0)
    assert float(d["combined_total_ehp_delta"]) == pytest.approx(ground_truth["combined_total_ehp_delta"], rel=0.03)
    assert float(d["interaction_effective_dps_delta"]) == pytest.approx(
        ground_truth["interaction_effective_dps_delta"], abs=max(50.0, abs(ground_truth["interaction_effective_dps_delta"]) * 0.05)
    )
    assert bool(d["rolled_back"]) is True


def test_per_slot_attribution_and_rankings(ground_truth: dict) -> None:
    d = _load()
    assert d["top_dps_slot"] == ground_truth["top_dps_slot"]
    assert d["top_ehp_slot"] == ground_truth["top_ehp_slot"]
    for slot in SLOTS:
        got = d["per_slot"][slot]
        exp = ground_truth["per_slot"][slot]
        assert float(got["effective_dps_delta"]) == pytest.approx(
            exp["effective_dps_delta"], abs=max(25.0, abs(exp["effective_dps_delta"]) * 0.03)
        )
        assert float(got["total_ehp_delta"]) == pytest.approx(
            exp["total_ehp_delta"], abs=max(25.0, abs(exp["total_ehp_delta"]) * 0.03)
        )
