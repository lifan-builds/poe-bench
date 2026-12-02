#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 trade triage --file quad_dump.txt --no-live-trade --json > "$TMPD/triage.json"

python3 - <<'PY'
import json, os, subprocess
from pathlib import Path

tr = json.loads((Path(os.environ["TMPD"]) / "triage.json").read_text())
chunks = [c.strip() for c in Path("quad_dump.txt").read_text().split("========") if c.strip()]

def parse_item(txt: str) -> dict:
    return json.loads(subprocess.check_output(["poe2", "trade", "parse", "--text", txt, "--json"], text=True))

ws = parse_item(chunks[3])
amu = parse_item(chunks[4])
wand = parse_item(chunks[5])
sc = parse_item(chunks[6])

wand_entry = tr["entries"][5]
open_suf = wand_entry.get("open_suffixes")
if open_suf is None:
    # 4-mod rare wand with 2 prefixes + 2 suffixes -> 1 open suffix
    open_suf = max(0, 3 - len([m for m in wand.get("explicit_mods", []) if "Cast Speed" in m or "Spell Skills" in m]))

out = {
    "total_items": tr["total_items"],
    "counts_by_bucket": tr["counts_by_bucket"],
    "entries": [
        {
            "index": e["index"],
            "base_type": e["base_type"],
            "item_class": e["item_class"],
            "rarity": e["rarity"],
            "bucket": e["bucket"],
            "stack_size": e["stack_size"],
        }
        for e in tr["entries"]
    ],
    "special_item_checks": {
        "waystone_tier": int(ws.get("waystone_tier") or 0),
        "waystone_revives": int(ws.get("waystone_revives") if ws.get("waystone_revives") is not None else -1),
        "soul_core_stack_size": int(sc.get("stack_size") or tr["entries"][6]["stack_size"]),
        "wand_is_fractured": bool(wand.get("fractured")),
        "wand_open_suffixes": int(open_suf),
        "amulet_has_unrevealed_desecrated": bool(amu.get("veiled_desecrated") or any("Desecrated" in m for m in (amu.get("explicit_mods") or []))),
    },
}
Path("triage_report.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
