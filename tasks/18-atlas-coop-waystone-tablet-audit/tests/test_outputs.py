# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from poe2brain.knowledge.regex import (
    POE2_COMPACT_REGEX_MAX_CHARS,
    build_poe2_regex,
)

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT = WS / "coop_atlas_report.json"


def _eval_poe2_regex(expr: str, text: str) -> bool:
    expr = expr.strip()
    assert len(expr) <= POE2_COMPACT_REGEX_MAX_CHARS, f"Regex >50 chars ({len(expr)}): {expr}"
    neg = False
    if expr.startswith("!"):
        neg = True
        expr = expr[1:]
    assert not expr.startswith('"!'), f"Invalid PoE2 negation syntax (! inside quotes): {expr}"
    if expr.startswith('"') and expr.endswith('"'):
        expr = expr[1:-1]
    hit = bool(re.search(expr, text, re.IGNORECASE))
    return (not hit) if neg else hit


def _load() -> dict:
    assert OUT.is_file(), "Missing coop_atlas_report.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_duo_safe_regex_and_card_classification() -> None:
    d = _load()
    rx = str(d["duo_safe_regex"])
    assert rx.startswith('!"') and rx.endswith('"') and len(rx) <= 50

    cards = json.loads((WS / "map_pool.json").read_text(encoding="utf-8"))
    by_id = {c["id"]: c["text"] for c in cards}

    # ws_clean MUST be safe; all 4 brick cards MUST be blocked!
    assert _eval_poe2_regex(rx, by_id["ws_clean"]) is True
    for bad_id in ("ws_less_recovery", "ws_minus_max_res", "ws_ele_pen", "ws_ele_weakness"):
        assert _eval_poe2_regex(rx, by_id[bad_id]) is False, f"Duo regex failed to block {bad_id}"

    assert sorted(d["safe_for_both"]) == ["ws_clean"]
    assert sorted(d["unsafe_for_duo"]) == sorted(
        ["ws_less_recovery", "ws_minus_max_res", "ws_ele_pen", "ws_ele_weakness"]
    )


def test_tablet_and_relic_presets_valid_under_50_chars() -> None:
    d = _load()
    tab_plan = build_poe2_regex(domain="tablet", preset="breach_juice", max_chars=50)
    rel_plan = build_poe2_regex(domain="relic", preset="sekhema_boss_carry", max_chars=50)
    tab = str(d["tablet_breach_regex"])
    rel = str(d["relic_honour_speed_regex"])
    assert 0 < len(tab) <= 50
    assert 0 < len(rel) <= 50
    assert tab == tab_plan.regex
    assert rel == rel_plan.regex
