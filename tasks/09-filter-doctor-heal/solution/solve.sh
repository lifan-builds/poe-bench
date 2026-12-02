#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 filter validate broken_legacy.filter --json > "$TMPD/val_before.json" || true
poe2 filter heal broken_legacy.filter --out healed.filter --json > "$TMPD/heal.json"
poe2 filter validate healed.filter --json > "$TMPD/val_after.json"

python3 - <<'PY'
import json, os
from pathlib import Path

vb = json.loads((Path(os.environ["TMPD"]) / "val_before.json").read_text())
hl = json.loads((Path(os.environ["TMPD"]) / "heal.json").read_text())
va = json.loads((Path(os.environ["TMPD"]) / "val_after.json").read_text())

out = {
    "errors_before": int(vb.get("error_count", hl.get("original_error_count", 0))),
    "errors_after": int(va["error_count"]),
    "valid_after": bool(va["valid"]),
    "pruned_blocks": int(hl.get("pruned_blocks", 0)),
    "fixes_applied_count": len(hl.get("fixes_applied", [])),
}
Path("heal_summary.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
