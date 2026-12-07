# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import hashlib
import importlib
import json
import os
import tempfile
import wave
from pathlib import Path

import pytest

WS = Path(os.environ.get("POE_BENCH_WORKSPACE", ".")).resolve()


def _gt_cache_path() -> Path:
    h = hashlib.sha256()
    for name in ("zh_bow.txt", "old_friend.filter", "spirit_walker.xml"):
        h.update((WS / name).read_bytes())
    return Path(tempfile.gettempdir()) / f"poebench_gt_20_{h.hexdigest()[:12]}.json"


@pytest.fixture(scope="module")
def gt() -> dict:
    cache = _gt_cache_path()
    if cache.is_file():
        return json.loads(cache.read_text(encoding="utf-8"))

    importlib.import_module("poe2brain.knowledge")
    from poe2brain.filters.validator import FilterValidator
    from poe2brain.knowledge.regex import compile_waystone_hazards
    from poe2brain.pob.service import BuildService

    val_before = FilterValidator().validate_text((WS / "old_friend.filter").read_text(encoding="utf-8"))

    svc = BuildService()
    try:
        svc.load_build((WS / "spirit_walker.xml").read_text(encoding="utf-8"), slot="gt_sw")
        stats = svc.get_stats(slot="gt_sw")
        _, _, _, safe = compile_waystone_hazards(build=stats, include_dangerous=True, max_chars=50)
    finally:
        svc.close()

    data = {
        "errors_before": int(val_before.error_count),
        "safe_regex": safe.regex,
        "safe_tokens": list(safe.tokens),
    }
    cache.write_text(json.dumps(data), encoding="utf-8")
    return data


@pytest.fixture(scope="module")
def summary() -> dict:
    p = WS / "e2e_summary.json"
    assert p.is_file(), "Missing deliverable e2e_summary.json"
    return json.loads(p.read_text(encoding="utf-8"))


def test_cn_bow_parsed_accurately(summary: dict) -> None:
    bow = summary["cn_bow"]
    assert bow["item_class"] == "Bows"
    assert str(bow["rarity"]).lower() == "rare"
    assert bow["name"] == "暴风之翼"
    assert bow["base_type"] == "狂热之弓"
    assert int(bow["item_level"]) == 82
    assert int(bow["quality"]) == 20
    assert int(bow["mod_count"]) == 4


def test_repaired_filter_validates_with_zero_errors(summary: dict, gt: dict) -> None:
    importlib.import_module("poe2brain.knowledge")
    from poe2brain.filters.validator import FilterValidator

    repaired = WS / "repaired_friend.filter"
    assert repaired.is_file(), "Missing repaired_friend.filter"
    report = FilterValidator().validate_text(repaired.read_text(encoding="utf-8"))
    assert report.valid is True, f"repaired_friend.filter has errors: {report.diagnostics}"
    assert report.error_count == 0

    rf = summary["repaired_filter"]
    assert int(rf["errors_before"]) == gt["errors_before"]
    assert int(rf["errors_after"]) == 0
    assert rf["valid_after"] is True


def test_night_studio_filter_cvd_and_wavs(summary: dict) -> None:
    importlib.import_module("poe2brain.knowledge")
    from poe2brain.filters.validator import FilterValidator

    filt = WS / "spirit_walker_night.filter"
    sounds_dir = WS / "sounds"
    assert filt.is_file(), "Missing spirit_walker_night.filter"
    assert sounds_dir.is_dir(), "Missing sounds/ directory"

    text = filt.read_text(encoding="utf-8")
    validator = FilterValidator()
    report_sounds = validator.validate_text(text, filter_dir=sounds_dir)
    report_ws = validator.validate_text(text, filter_dir=WS)
    assert report_sounds.valid or report_ws.valid, (
        f"spirit_walker_night.filter invalid: {report_sounds.diagnostics}"
    )

    wavs = sorted(sounds_dir.rglob("*.wav"))
    assert len(wavs) >= 6, f"Expected >= 6 WAV files, found {len(wavs)}"
    for wf in wavs[:6]:
        with wave.open(str(wf), "rb") as w:
            assert w.getframerate() == 44100
            assert w.getnchannels() == 2
            assert w.getnframes() > 4000

    ns = summary["night_studio"]
    assert ns["valid"] is True
    assert int(ns["error_count"]) == 0
    assert ns["cvd_safe"] is True
    assert abs(float(ns["lowpass_hz"]) - 2000.0) <= 1.0
    assert int(ns["wav_file_count"]) == len(wavs)
    assert "Spears" in ns["weapon_classes"]
    assert "Bucklers" in ns["offhand_classes"]


def test_waystone_regex_tailored_and_valid(summary: dict, gt: dict) -> None:
    wr = summary["waystone_regex"]
    rx = str(wr["safe_runnable_regex"])
    assert rx.startswith('!"') and rx.endswith('"'), f"Expected negated regex, got {rx!r}"
    assert len(rx) <= 50, f"Regex exceeds 50 chars: {len(rx)}"
    assert int(wr["char_length"]) == len(rx)
    assert wr["within_client_limit"] is True
    assert set(t.lower() for t in wr["tokens"]) == set(t.lower() for t in gt["safe_tokens"])
