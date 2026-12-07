# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from poe2brain.knowledge.regex import (
    POE2_COMPACT_REGEX_MAX_CHARS,
    compile_waystone_hazards,
    waystone_revives_for_mod_count,
)
from poe2brain.pob import BuildService

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT = WS / "regex_bundle.json"


def _load() -> dict:
    assert OUT.is_file(), "Missing regex_bundle.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def _eval_poe2_stash_regex(expr: str, text: str) -> bool:
    """Evaluate PoE2 stash search syntax (`"pat"` or `!"pat"`)."""
    expr = expr.strip()
    assert len(expr) <= POE2_COMPACT_REGEX_MAX_CHARS, f"Regex exceeds 50 chars ({len(expr)}): {expr}"
    negated = False
    if expr.startswith("!"):
        negated = True
        expr = expr[1:]
    assert not expr.startswith('"!'), f"Invalid PoE2 negation syntax (! inside quotes): {expr}"
    if expr.startswith('"') and expr.endswith('"'):
        expr = expr[1:-1]
    matched = bool(re.search(expr, text, re.IGNORECASE))
    return (not matched) if negated else matched


def test_es_ci_safe_regex_exact_corpus_match() -> None:
    d = _load()
    expr = str(d["es_ci_safe_regex"])
    assert expr.startswith('!"') and expr.endswith('"'), f"Expected !\"...\" syntax, got {expr!r}"
    assert len(expr) <= 50

    _, hazards, _, _ = compile_waystone_hazards(archetypes=["es_ci"], max_chars=50)
    assert int(d["es_ci_brick_count"]) == len(hazards)

    # Every brick sample MUST be hidden (eval == False)
    for hz in hazards:
        for sample in hz.stat_lines:
            assert _eval_poe2_stash_regex(expr, sample) is False, (
                f"es_ci_safe_regex failed to hide hazard {hz.hazard_id}: {sample!r}"
            )

    # Safe Waystone text MUST remain visible (eval == True)
    safe_samples = [
        "Monsters deal 25% of Damage as Extra Fire\nMonsters have 30% increased Attack Speed",
        "Area contains 20% more Monster Packs\n30% increased Magic Monsters",
    ]
    for safe in safe_samples:
        assert _eval_poe2_stash_regex(expr, safe) is True, f"False positive on safe mod: {safe!r}"


def test_juicing_regex_boundary_accuracy() -> None:
    d = _load()
    expr = str(d["juicing_regex"])
    assert len(expr) <= 50

    must_match = [
        "Waystone Drop Chance: +120% (augmented)\nPack Size: +10% (augmented)",
        "Waystone Drop Chance: +185% (augmented)\nPack Size: +12% (augmented)",
        "Waystone Drop Chance: +1000% (augmented)\nPack Size: +5% (augmented)",
        "Waystone Drop Chance: +50% (augmented)\nPack Size: +20% (augmented)",
        "Waystone Drop Chance: +50% (augmented)\nPack Size: +35% (augmented)",
        "Waystone Drop Chance: +50% (augmented)\nPack Size: +100% (augmented)",
    ]
    must_not_match = [
        "Waystone Drop Chance: +119% (augmented)\nPack Size: +19% (augmented)",
        "Waystone Drop Chance: +95% (augmented)\nPack Size: +15% (augmented)",
    ]
    for txt in must_match:
        assert _eval_poe2_stash_regex(expr, txt) is True, f"Juicing regex missed: {txt!r}"
    for txt in must_not_match:
        assert _eval_poe2_stash_regex(expr, txt) is False, f"Juicing regex false-matched: {txt!r}"


def test_build_hydrated_regex_and_revive_schedule() -> None:
    d = _load()
    svc = BuildService()
    try:
        st = svc.load_build((WS / "amazon_ice_shot.xml").read_text(encoding="utf-8"), slot="gt_rx")
        _, hazards, _, _ = compile_waystone_hazards(build=st, max_chars=50)
    finally:
        svc.close()

    b_expr = str(d["build_safe_regex"])
    assert b_expr.startswith('!"') and b_expr.endswith('"') and len(b_expr) <= 50
    expected_hz = {h.hazard_id for h in hazards}
    assert set(d["build_hazard_ids"]) == expected_hz

    rev = d["revives_by_mod_count"]
    for mc in (0, 2, 4, 6):
        assert int(rev[str(mc)]) == waystone_revives_for_mod_count(mc)
