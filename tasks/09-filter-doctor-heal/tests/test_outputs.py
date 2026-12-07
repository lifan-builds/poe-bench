# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import json
import os
from pathlib import Path

from poe2brain.filters.validator import FilterValidator

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT_FILTER = WS / "healed.filter"
OUT_JSON = WS / "heal_summary.json"


def test_deliverables_exist() -> None:
    assert OUT_FILTER.is_file(), "Missing healed.filter"
    assert OUT_JSON.is_file(), "Missing heal_summary.json"


def test_healed_filter_passes_7_trap_validator() -> None:
    val = FilterValidator()
    text = OUT_FILTER.read_text(encoding="utf-8")
    res = val.validate_text(text)
    assert res.valid, f"healed.filter failed validation: {[d.message for d in res.diagnostics]}"
    assert res.error_count == 0
    assert "MapTier" not in text
    assert "SocketGroup" not in text
    assert "Expert Hexer's Robe" not in text
    assert "Fist of Kalguur" not in text
    assert "WaystoneTier" in text
    assert "Body Armours" in text
    assert "Hexer's Robe" in text
    assert "Divine Orb" in text


def test_heal_summary_matches_validation() -> None:
    val = FilterValidator()
    before = val.validate_text((WS / "broken_legacy.filter").read_text(encoding="utf-8"))
    summary = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    assert int(summary["errors_before"]) == int(before.error_count)
    assert int(summary["errors_after"]) == 0
    assert bool(summary["valid_after"]) is True
    assert int(summary["pruned_blocks"]) >= 1
    assert int(summary["fixes_applied_count"]) >= 3
