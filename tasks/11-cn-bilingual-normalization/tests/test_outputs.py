# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import json
import os
from pathlib import Path

from poe2brain.knowledge.meta import MetaService
from poe2brain.knowledge.service import KnowledgeService
from poe2brain.knowledge.zh_aliases import build_names_zh
from poe2brain.trade.item_parser import parse_clipboard_item

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT = WS / "cn_resolution.json"


def _load() -> dict:
    assert OUT.is_file(), "Missing cn_resolution.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_tencent_clipboard_bow_parsed() -> None:
    gt = parse_clipboard_item((WS / "zh_bow_clipboard.txt").read_text(encoding="utf-8"))
    bow = _load()["clipboard_bow"]
    assert bow["item_class"] == gt.item_class
    assert str(bow["rarity"]).lower() == str(gt.rarity.value if hasattr(gt.rarity, "value") else gt.rarity).lower()
    assert bow["name"] == gt.name
    assert bow["base_type"] == gt.base_type
    assert int(bow["item_level"]) == int(gt.item_level or 0)
    assert bool(bow["corrupted"]) is bool(gt.corrupted)


def test_chinese_gems_resolved_accurately() -> None:
    ks = KnowledgeService()
    gems = _load()["gems"]
    for q in ("拉基亚塔的流光", "冰凇", "烈焰爆破", "崩雷鸣"):
        assert q in gems, f"Missing gem key {q}"
        gt = ks.inspect_gem(q)
        got = gems[q]
        assert got["english_name"] == gt.name
        assert got["resolved_from"] == q
        assert got["gem_kind"] == gt.gem_kind
        assert got["support_tier"] == gt.support_tier
        assert bool(got["has_alt_quality"]) is bool(gt.alt_quality_stats)


def test_ascendancy_and_passives_zh_cn() -> None:
    ms = MetaService()
    ac = _load()["ascendancy_and_class"]
    assert ac["ascendancy_english_name"] == "Gemling Legionnaire"
    assert ac["class_english_name"] == "Mercenary"
    exp_merc = sorted(a.name for a in ms.list_ascendancies("佣兵", blind=True))
    assert sorted(ac["mercenary_ascendancies"]) == exp_merc

    zh_passives = build_names_zh()["passive"]
    got_p = _load()["passives_zh_cn"]
    for en in ("Bolstering Implants", "Motoric Implants", "Neurological Implants"):
        assert got_p.get(en) == zh_passives[en], f"Expected {zh_passives[en]} for {en}, got {got_p.get(en)}"
