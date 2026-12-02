#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load amazon_ice_shot.xml --slot base --json >/dev/null
poe2 pob supports --slot base --best-swap --dewater --top 10 --json > "$TMPD/sup.json"

python3 - <<'PY'
import json, os, xml.etree.ElementTree as ET
from pathlib import Path

sup = json.loads((Path(os.environ["TMPD"]) / "sup.json").read_text())
top = sup["candidates"][0]

tree = ET.parse("amazon_ice_shot.xml")
root = tree.getroot()
for sk in root.findall(".//Skills/SkillSet/Skill"):
    gems = sk.findall("Gem")
    if any(g.attrib.get("nameSpec") == "Ice Shot" for g in gems):
        for g in gems:
            if g.attrib.get("nameSpec") == top["replaces_gem"]:
                g.attrib["gemId"] = top["gem_id"]
                g.attrib["nameSpec"] = top["name"]
                g.attrib.pop("skillId", None)
                g.attrib.pop("variantId", None)
                break
tree.write("upgraded_build.xml", encoding="utf-8", xml_declaration=True)
PY

poe2 pob load upgraded_build.xml --slot verify --json >/dev/null
poe2 pob audit --slot verify --json > "$TMPD/verify_audit.json"

python3 - <<'PY'
import json, os
from pathlib import Path

sup = json.loads((Path(os.environ["TMPD"]) / "sup.json").read_text())
top = sup["candidates"][0]
ef = next(c for c in sup["candidates"] if c["name"] == "Elemental Focus")
aud = json.loads((Path(os.environ["TMPD"]) / "verify_audit.json").read_text())
ver_dps = aud["sustainable_pinnacle_stats"]["effective_dps"]

out = {
    "active_skill": sup["active_skill_label"],
    "replaced_gem": top["replaces_gem"],
    "top_candidate_gem": top["name"],
    "top_candidate_gem_id": top["gem_id"],
    "dps_before": round(top["dps_before"], 2),
    "dps_after": round(top["dps_after"], 2),
    "dps_pct": round(top["dps_pct"], 2),
    "top_attributes_met_after": bool(top["attributes_met_after"]),
    "elemental_focus_dps_pct": round(ef["dps_pct"], 2),
    "elemental_focus_attributes_met": bool(ef["attributes_met_after"]),
    "verified_upgraded_sustainable_dps": round(ver_dps, 2),
}
Path("swap_result.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
