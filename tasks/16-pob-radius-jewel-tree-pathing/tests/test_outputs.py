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
OUT = WS / "tree_jewel_plan.json"


@pytest.fixture(scope="module")
def ground_truth() -> dict:
    h = hashlib.sha256()
    h.update(getattr(poe2brain, "__version__", "0").encode())
    h.update((WS / "amazon_ice_shot.xml").read_bytes())
    cache = Path(tempfile.gettempdir()) / f"poebench_gt_16_{h.hexdigest()[:16]}.json"
    if cache.is_file():
        return json.loads(cache.read_text(encoding="utf-8"))

    importlib.import_module("poe2brain.knowledge")
    from poe2brain.pob import BuildService

    svc = BuildService()
    try:
        svc.load_build((WS / "amazon_ice_shot.xml").read_text(encoding="utf-8"), slot="gt_rj")
        cm = svc.rank_radius_jewels("Controlled Metamorphosis", slot="gt_rj", top_n=3)
        an = svc.rank_passive_upgrades(slot="gt_rj", mode="anoint", top_n=3)
        pp = svc.rank_passive_upgrades(slot="gt_rj", mode="perPoint", top_n=3)
        c0 = cm.candidates[0]
        a0 = an[0]
        data = {
            "cm": {
                "socket_node_id": int(c0.socket_node_id),
                "ring_label": c0.ring_label,
                "socket_allocated": bool(c0.socket_allocated),
                "value_delta": float(c0.delta),
            },
            "anoint": {
                "name": a0.name,
                "node_id": int(a0.node_id),
                "single_node_pct": float(a0.single_node_pct),
            },
            "per_point": [
                {
                    "name": u.name,
                    "node_id": int(u.node_id),
                    "path_dist": int(u.path_dist),
                    "per_point_pct": float(u.per_point_pct),
                }
                for u in pp[:2]
            ],
        }
        cache.write_text(json.dumps(data), encoding="utf-8")
        return data
    finally:
        svc.close()


def _load() -> dict:
    assert OUT.is_file(), "Missing tree_jewel_plan.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_controlled_metamorphosis_placement(ground_truth: dict) -> None:
    cm = _load()["controlled_metamorphosis"]
    gt = ground_truth["cm"]
    assert int(cm["socket_node_id"]) == gt["socket_node_id"]
    assert gt["ring_label"].split("(")[0].strip().lower() in cm["ring_label"].lower()
    assert bool(cm["socket_allocated"]) is gt["socket_allocated"]
    assert float(cm["value_delta"]) == pytest.approx(gt["value_delta"], rel=0.02)


def test_anoint_and_per_point_passives(ground_truth: dict) -> None:
    d = _load()
    an = d["top_anoint"]
    gt_an = ground_truth["anoint"]
    assert an["name"] == gt_an["name"]
    assert int(an["node_id"]) == gt_an["node_id"]
    assert float(an["single_node_pct"]) == pytest.approx(gt_an["single_node_pct"], abs=0.5)

    pp = d["top_per_point_dps"]
    assert len(pp) == 2
    for got, exp in zip(pp, ground_truth["per_point"], strict=True):
        assert got["name"] == exp["name"]
        assert int(got["node_id"]) == exp["node_id"]
        assert int(got["path_dist"]) == exp["path_dist"]
        assert float(got["per_point_pct"]) == pytest.approx(exp["per_point_pct"], abs=0.5)
