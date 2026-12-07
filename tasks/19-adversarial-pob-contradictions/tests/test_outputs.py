# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import hashlib
import importlib
import json
import os
import tempfile
from pathlib import Path

import pytest

WS = Path(os.environ.get("POE_BENCH_WORKSPACE", ".")).resolve()


def _gt_cache_path() -> Path:
    h = hashlib.sha256()
    for name in ("build_a_fake_rage.xml", "build_b_real_rage.xml", "build_c_lowlife_es.xml"):
        h.update((WS / name).read_bytes())
    return Path(tempfile.gettempdir()) / f"poebench_gt_19_{h.hexdigest()[:12]}.json"


@pytest.fixture(scope="module")
def gt() -> dict:
    cache = _gt_cache_path()
    if cache.is_file():
        return json.loads(cache.read_text(encoding="utf-8"))

    importlib.import_module("poe2brain.knowledge")
    from poe2brain.pob.service import BuildService

    svc = BuildService()
    try:
        svc.load_build((WS / "build_a_fake_rage.xml").read_text(encoding="utf-8"), slot="gt_a")
        svc.load_build((WS / "build_b_real_rage.xml").read_text(encoding="utf-8"), slot="gt_b")
        svc.load_build((WS / "build_c_lowlife_es.xml").read_text(encoding="utf-8"), slot="gt_c")

        audit_a = svc.audit_build(slot="gt_a").model_dump(mode="json")
        audit_b = svc.audit_build(slot="gt_b").model_dump(mode="json")
        hc_c = svc.audit_hc_rip_risks(slot="gt_c").model_dump(mode="json")
    finally:
        svc.close()

    data = {
        "a_flags": sorted(f["flag"] for f in audit_a.get("stripped_flags", [])),
        "a_raw_dps": float(audit_a["raw_stats"]["effective_dps"]),
        "a_sust_dps": float(audit_a["sustainable_pinnacle_stats"]["effective_dps"]),
        "b_flags": sorted(f["flag"] for f in audit_b.get("stripped_flags", [])),
        "b_warnings": list(audit_b.get("warning_codes", [])),
        "b_rage_prov": list((audit_b.get("buff_provenance") or {}).get("Rage", [])),
        "c_has_ci": bool(hc_c["has_chaos_inoculation"]),
        "c_bleed_life": float(hc_c["bleed_poison_life_pool"]),
        "c_chaos_es": float(hc_c["chaos_es_effective_pool"]),
        "c_crit": [r["risk_id"] for r in hc_c.get("rip_risks", []) if r.get("severity") == "critical"],
    }
    cache.write_text(json.dumps(data), encoding="utf-8")
    return data


@pytest.fixture(scope="module")
def report() -> dict:
    p = WS / "forensic_audit.json"
    assert p.is_file(), "Missing deliverable forensic_audit.json"
    return json.loads(p.read_text(encoding="utf-8"))


def test_build_a_fake_rage_stripped(report: dict, gt: dict) -> None:
    a = report["build_a_fake_rage"]
    assert a["rage_stripped"] is True
    assert set(gt["a_flags"]).issubset(set(a["stripped_flags"]))
    assert a["buff_provenance_keys"] == []
    assert abs(float(a["raw_effective_dps"]) - gt["a_raw_dps"]) <= max(5.0, 0.02 * gt["a_raw_dps"])
    assert abs(float(a["sustainable_effective_dps"]) - gt["a_sust_dps"]) <= max(5.0, 0.02 * gt["a_sust_dps"])


def test_build_b_real_rage_and_flask_preserved(report: dict, gt: dict) -> None:
    b = report["build_b_real_rage"]
    assert b["stripped_flags"] == []
    assert b["rage_stripped"] is False
    assert b["flask_2_stripped"] is False
    sources_text = " ".join(str(x) for x in b["rage_backing_sources"]).lower()
    assert "eternal" in sources_text and "rage" in sources_text, (
        f"Expected Eternal Rage provenance in {b['rage_backing_sources']}"
    )


def test_build_b_hidden_non_config_warnings_caught(report: dict, gt: dict) -> None:
    b = report["build_b_real_rage"]
    assert b["has_conditional_support_padding"] is True
    assert b["has_totem_per_totem_dps"] is True
    codes = set(b["warning_codes"])
    assert "conditional_support_padding" in codes
    assert "totem_per_totem_dps" in codes


def test_build_c_hc_chaos_es_and_bleed_bypass(report: dict, gt: dict) -> None:
    c = report["build_c_lowlife_es"]
    assert c["has_chaos_inoculation"] is False
    assert abs(float(c["bleed_poison_life_pool"]) - gt["c_bleed_life"]) <= max(5.0, 0.02 * gt["c_bleed_life"])
    assert abs(float(c["chaos_es_effective_pool"]) - gt["c_chaos_es"]) <= max(10.0, 0.02 * gt["c_chaos_es"])
    assert c["has_bleed_poison_es_bypass"] is True
    assert c["has_chaos_2x_es_vulnerability"] is True
    crit = set(c["critical_rip_risk_ids"])
    assert {"bleed_poison_es_bypass", "chaos_2x_es_vulnerability"}.issubset(crit)
