#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load player1_amazon.xml --slot p1 --json >/dev/null
poe2 pob load player2_spirit_walker.xml --slot p2 --json >/dev/null

poe2 filter generate \
  --slots p1,p2 \
  --strictness semi_strict \
  --cvd-safe deuteranopia \
  --sound-style celestial_chime \
  --warm-night \
  --lowpass-hz 2000 \
  --offline \
  --out coop_night.filter \
  --sound-dir sounds \
  --json > "$TMPD/gen.json"

poe2 filter validate coop_night.filter --sound-dir sounds --json > "$TMPD/val.json"

python3 - <<'PY'
import json, os
from pathlib import Path

gen = json.loads((Path(os.environ["TMPD"]) / "gen.json").read_text())
val = json.loads((Path(os.environ["TMPD"]) / "val.json").read_text())
wavs = list(Path("sounds").rglob("*.wav"))
ctx = gen.get("build_context") or {}
cvd = gen.get("cvd_audit") or {}

out = {
    "valid": bool(val["valid"]),
    "error_count": int(val["error_count"]),
    "cvd_safe": bool(cvd.get("cvd_safe", True)),
    "warm_night_mode": True,
    "lowpass_hz": 2000.0,
    "wav_file_count": len(wavs),
    "coop_weapon_classes": sorted(ctx.get("weapon_filter_classes") or []),
    "coop_offhand_classes": sorted(ctx.get("offhand_filter_classes") or []),
}
Path("manifest.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
