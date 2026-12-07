# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import json
import os
import wave
from pathlib import Path

from poe2brain.filters.validator import FilterValidator

WS = Path(os.environ["POE_BENCH_WORKSPACE"])
OUT_FILTER = WS / "coop_night.filter"
OUT_MANIFEST = WS / "manifest.json"
SOUNDS_DIR = WS / "sounds"


def test_deliverables_exist() -> None:
    assert OUT_FILTER.is_file(), "Missing coop_night.filter"
    assert OUT_MANIFEST.is_file(), "Missing manifest.json"
    assert SOUNDS_DIR.is_dir(), "Missing sounds/ directory"


def test_filter_validates_with_sounds_and_coop_classes() -> None:
    text = OUT_FILTER.read_text(encoding="utf-8")
    val = FilterValidator()
    res_sounds = val.validate_text(text, filter_dir=SOUNDS_DIR)
    res_ws = val.validate_text(text, filter_dir=WS)
    res = res_sounds if res_sounds.valid else res_ws
    assert res.valid, f"coop_night.filter failed validation: {[d.message for d in res.diagnostics]}"
    assert res.error_count == 0

    # Both players' weapon/offhand classes must be tailored into the filter
    for cls_name in ("Bows", "Quivers", "Spears", "Bucklers"):
        assert cls_name in text, f"Expected co-op class {cls_name!r} highlighted in coop_night.filter"


def test_soundpack_wavs_valid_44k_stereo() -> None:
    wavs = sorted(SOUNDS_DIR.rglob("*.wav"))
    assert len(wavs) >= 6, f"Expected >=6 generated WAV clips under sounds/, found {len(wavs)}"
    with wave.open(str(wavs[0]), "rb") as wf:
        assert wf.getframerate() == 44100
        assert wf.getnchannels() == 2
        assert wf.getnframes() > 4410


def test_manifest_matches_constraints() -> None:
    m = json.loads(OUT_MANIFEST.read_text(encoding="utf-8"))
    assert bool(m["valid"]) is True
    assert int(m["error_count"]) == 0
    assert bool(m["cvd_safe"]) is True
    assert bool(m["warm_night_mode"]) is True
    assert float(m["lowpass_hz"]) <= 2000.0 and float(m["lowpass_hz"]) > 0
    wavs = list(SOUNDS_DIR.rglob("*.wav"))
    assert int(m["wav_file_count"]) == len(wavs)
    weapons = set(m["coop_weapon_classes"])
    offhands = set(m["coop_offhand_classes"])
    assert {"Bows", "Spears"}.issubset(weapons)
    assert {"Quivers", "Bucklers"}.issubset(offhands)
