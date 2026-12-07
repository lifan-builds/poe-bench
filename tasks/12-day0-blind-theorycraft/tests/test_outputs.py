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
from poe2brain.knowledge.meta import MetaService
from poe2brain.pob.day0_probe import probe_ascendancy_day0

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT = WS / "day0_report.json"

NOVELTY_ASCS = [
    "Martial Artist",
    "Spirit Walker",
    "Gemling Legionnaire",
    "Pathfinder",
    "Witchhunter",
]
PROBE_ASCS = [
    "Infernalist",
    "Disciple of Varashta",
    "Martial Artist",
    "Abyssal Lich",
    "Acolyte of Chayula",
    "Warbringer",
]


@pytest.fixture(scope="module")
def ground_truth() -> dict:
    h = hashlib.sha256()
    h.update(getattr(poe2brain, "__version__", "0").encode())
    h.update((WS / "day0_brief.json").read_bytes())
    cache_file = Path(tempfile.gettempdir()) / f"poebench_gt_12_{h.hexdigest()[:16]}.json"
    if cache_file.is_file():
        return json.loads(cache_file.read_text(encoding="utf-8"))

    ms = MetaService()
    diffs = {}
    for name in NOVELTY_ASCS:
        prim = ms.inspect_ascendancy(name, blind=True, diff_from="0_4").primary
        pd = prim.patch_diff
        diffs[name] = {
            "class_name": prim.class_name,
            "is_new_in_patch": bool(pd.is_new_in_patch),
            "added_notables_count": len(pd.added_notables),
            "removed_notables_count": len(pd.removed_notables),
            "modified_notables_count": len(pd.modified_notables),
        }

    probes = {}
    notable_map = {}
    for name in PROBE_ASCS:
        pr = probe_ascendancy_day0(name)
        probes[name] = {
            "template": pr.template,
            "best_8pt_dps_mult": pr.best_8pt_dps.dps_mult,
            "best_8pt_ehp_mult": pr.best_8pt_ehp.ehp_mult,
            "has_inflation_warnings": bool(pr.inflation_warnings),
            "zero_spirit_tax": bool(pr.hc_tail_risk.zero_spirit_tax),
            "bleed_poison_es_safe": bool(pr.hc_tail_risk.bleed_poison_es_safe),
        }
        notable_map[name] = {
            n.notable_name: {
                "dps_mult": n.dps_mult,
                "ehp_mult": n.ehp_mult,
                "block_chance": n.block_chance,
                "unmodeled_tags": sorted(n.unmodeled_tags),
            }
            for n in pr.notable_deltas
        }

    data = {"diffs": diffs, "probes": probes, "notables": notable_map}
    cache_file.write_text(json.dumps(data), encoding="utf-8")
    return data


def _load() -> dict:
    assert OUT.is_file(), "Missing day0_report.json"
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_blind_patch_diffs_and_cannibalization(ground_truth: dict) -> None:
    d = _load()
    for name in NOVELTY_ASCS:
        gt = ground_truth["diffs"][name]
        got = d["patch_diffs"][name]
        assert got["class_name"] == gt["class_name"]
        assert bool(got["is_new_in_patch"]) is bool(gt["is_new_in_patch"])
        assert int(got["added_notables_count"]) == int(gt["added_notables_count"])
        assert int(got["removed_notables_count"]) == int(gt["removed_notables_count"])
        assert int(got["modified_notables_count"]) == int(gt["modified_notables_count"])
    assert d["invoker_new_sibling_ascendancy"] == "Martial Artist"


def test_geared_l90_probes_and_inflation_guard(ground_truth: dict) -> None:
    probes = _load()["probes"]
    for name in PROBE_ASCS:
        gt = ground_truth["probes"][name]
        got = probes[name]
        assert got["template"] == gt["template"]
        assert float(got["best_8pt_dps_mult"]) == pytest.approx(gt["best_8pt_dps_mult"], rel=0.02)
        assert float(got["best_8pt_ehp_mult"]) == pytest.approx(gt["best_8pt_ehp_mult"], rel=0.02)
        assert bool(got["has_inflation_warnings"]) is bool(gt["has_inflation_warnings"])
        assert bool(got["zero_spirit_tax"]) is bool(gt["zero_spirit_tax"])
        assert bool(got["bleed_poison_es_safe"]) is bool(gt["bleed_poison_es_safe"])


def test_unlock_aware_and_unmodeled_key_checks(ground_truth: dict) -> None:
    kc = _load()["key_checks"]
    nb = ground_truth["notables"]

    assert sorted(kc["infernalist_pyromantic_pact_unmodeled_tags"]) == nb["Infernalist"]["Pyromantic Pact"]["unmodeled_tags"]
    assert float(kc["varashta_instruments_of_power_dps_mult"]) == pytest.approx(
        nb["Disciple of Varashta"]["Instruments of Power"]["dps_mult"], rel=0.02
    )
    assert float(kc["martial_artist_runic_meridians_ehp_mult"]) == pytest.approx(
        nb["Martial Artist"]["Runic Meridians"]["ehp_mult"], rel=0.02
    )
    assert float(kc["warbringer_turtle_charm_block_chance"]) == pytest.approx(
        nb["Warbringer"]["Turtle Charm"]["block_chance"], abs=1.0
    )
