#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 trade parse --file zh_bow.txt --json > "$TMPD/bow.json"

poe2 filter validate old_friend.filter --json > "$TMPD/val_before.json" || true
poe2 filter heal old_friend.filter --out repaired_friend.filter --json > "$TMPD/heal.json"
poe2 filter validate repaired_friend.filter --json > "$TMPD/val_after.json"

poe2 pob load spirit_walker.xml --slot sw --json >/dev/null
poe2 filter generate \
  --slot sw \
  --strictness semi_strict \
  --cvd-safe deuteranopia \
  --sound-style celestial_chime \
  --warm-night \
  --lowpass-hz 2000 \
  --offline \
  --out spirit_walker_night.filter \
  --sound-dir sounds \
  --json > "$TMPD/gen.json"
poe2 filter validate spirit_walker_night.filter --sound-dir sounds --json > "$TMPD/val_night.json"

poe2 wiki regex --domain waystone --avoid-hazards --include-dangerous --slot sw --max-chars 50 --json > "$TMPD/regex.json"

python3 - <<'PY'
import json, os
from pathlib import Path

tmp = Path(os.environ["TMPD"])
bow = json.loads((tmp / "bow.json").read_text(encoding="utf-8"))
vb = json.loads((tmp / "val_before.json").read_text(encoding="utf-8"))
va = json.loads((tmp / "val_after.json").read_text(encoding="utf-8"))
gen = json.loads((tmp / "gen.json").read_text(encoding="utf-8"))
vn = json.loads((tmp / "val_night.json").read_text(encoding="utf-8"))
rx = json.loads((tmp / "regex.json").read_text(encoding="utf-8"))

wavs = list(Path("sounds").rglob("*.wav"))
ctx = gen.get("build_context") or {}
cvd = gen.get("cvd_audit") or {}
safe_rx = str(rx["regex"])
inner = safe_rx[2:-1] if safe_rx.startswith('!"') and safe_rx.endswith('"') else safe_rx
safe_tokens = [tok for tok in inner.split("|") if tok]

out = {
    "cn_bow": {
        "item_class": bow["item_class"],
        "rarity": str(bow["rarity"]).lower(),
        "name": bow["name"],
        "base_type": bow["base_type"],
        "item_level": int(bow.get("item_level") or 0),
        "quality": int(bow.get("quality") or 0),
        "mod_count": len(bow.get("mods") or []),
    },
    "repaired_filter": {
        "errors_before": int(vb.get("error_count", 0)),
        "errors_after": int(va["error_count"]),
        "valid_after": bool(va["valid"]),
    },
    "night_studio": {
        "valid": bool(vn["valid"]),
        "error_count": int(vn["error_count"]),
        "cvd_safe": bool(cvd.get("cvd_safe", True)),
        "lowpass_hz": 2000.0,
        "wav_file_count": len(wavs),
        "weapon_classes": sorted(ctx.get("weapon_filter_classes") or []),
        "offhand_classes": sorted(ctx.get("offhand_filter_classes") or []),
    },
    "waystone_regex": {
        "safe_runnable_regex": safe_rx,
        "char_length": int(rx["char_length"]),
        "within_client_limit": bool(rx["within_client_limit"]),
        "tokens": safe_tokens,
    },
}

Path("e2e_summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
PY
