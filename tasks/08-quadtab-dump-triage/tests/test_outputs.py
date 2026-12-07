# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import json
import os
from pathlib import Path

from poe2brain.trade.advisor import TradeAdvisor

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT = WS / "triage_report.json"


def _load() -> dict:
    assert OUT.is_file(), "Missing triage_report.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_triage_counts_and_buckets() -> None:
    raw = (WS / "quad_dump.txt").read_text(encoding="utf-8")
    adv = TradeAdvisor()
    gt = adv.triage_clipboard_dump(raw, live_trade=False)

    d = _load()
    assert int(d["total_items"]) == gt.total_items
    for bucket, cnt in gt.counts_by_bucket.items():
        assert int(d["counts_by_bucket"][bucket]) == int(cnt), f"Bucket {bucket} mismatch"

    entries = d["entries"]
    assert len(entries) == len(gt.entries)
    for got, exp in zip(entries, gt.entries, strict=True):
        assert int(got["index"]) == int(exp.index)
        assert got["base_type"] == exp.base_type
        assert got["bucket"] == str(exp.bucket.value if hasattr(exp.bucket, "value") else exp.bucket)
        assert int(got["stack_size"]) == int(exp.stack_size)


def test_special_item_parsed_flags() -> None:
    sc = _load()["special_item_checks"]
    assert int(sc["waystone_tier"]) == 15
    assert int(sc["waystone_revives"]) == 0
    assert int(sc["soul_core_stack_size"]) == 3
    assert bool(sc["wand_is_fractured"]) is True
    assert int(sc["wand_open_suffixes"]) >= 1
    assert bool(sc["amulet_has_unrevealed_desecrated"]) is True
