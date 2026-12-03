#!/usr/bin/env bash
set -euo pipefail
TMPD=$(mktemp -d)
trap 'rm -rf "$TMPD"' EXIT
export TMPD

poe2 pob load broken_amazon.xml --slot orig --json >/dev/null
poe2 pob supports --slot orig --best-swap --dewater --top 5 --json > "$TMPD/sup.json"

python3 - <<'PY'
import json, os, re, xml.etree.ElementTree as ET
from pathlib import Path

sup = json.loads((Path(os.environ["TMPD"]) / "sup.json").read_text())
top = sup["candidates"][0]

tree = ET.parse("broken_amazon.xml")
root = tree.getroot()

# 1. Disable duplicate Eternal Rage skill group (group #3, 100 Spirit -> +4 unreserved Spirit)
#    while keeping item/other Eternal Rage enabled so Rage stays sustained
disabled_er = False
for sk in root.findall(".//Skills/SkillSet/Skill"):
    gems = sk.findall("Gem")
    names = [g.attrib.get("nameSpec", "") for g in gems]
    if names == ["Eternal Rage"] and sk.attrib.get("enabled", "true") == "true" and not disabled_er:
        sk.attrib["enabled"] = "false"
        disabled_er = True
    # 2. Legal 6-link support swap: replace weakest Stoicism II with Hit and Run
    if "Ice Shot" in names:
        for g in gems:
            if g.attrib.get("nameSpec") == top["replaces_gem"]:
                g.attrib["gemId"] = top["gem_id"]
                g.attrib["nameSpec"] = top["name"]
                g.attrib.pop("skillId", None)
                g.attrib.pop("variantId", None)
                break

# 3. Socket 3 Soul Core of Tacati (+13% Chaos Res each = +39% -> 60% Chaos Res) into Helmet (2) + Gloves (1)
slot_item_ids = {}
for sl in root.findall(".//Items/ItemSet[@id='1']/Slot"):
    slot_item_ids[sl.attrib["name"]] = sl.attrib.get("itemId")

def replace_runes_with_tacati(item_elem, count: int) -> None:
    lines = (item_elem.text or "").splitlines()
    new_lines = []
    replaced_rune_lines = 0
    replaced_mod_lines = 0
    for ln in lines:
        if ln.strip().startswith("Rune:") and replaced_rune_lines < count:
            new_lines.append("Rune: Soul Core of Tacati")
            replaced_rune_lines += 1
        elif "{rune}" in ln and replaced_mod_lines < count:
            new_lines.append("{enchant}{rune}+13% to Chaos Resistance")
            replaced_mod_lines += 1
        else:
            new_lines.append(ln)
    # If item had fewer rune mod lines than requested, inject remaining chaos rune mods after Implicits line
    if replaced_mod_lines < count:
        needed = count - replaced_mod_lines
        out_lines = []
        injected = False
        for ln in new_lines:
            if ln.strip().startswith("Implicits:") and not injected:
                n_imp = int(ln.split(":", 1)[1].strip())
                out_lines.append(f"Implicits: {n_imp + needed}")
                for _ in range(needed):
                    out_lines.append("{enchant}{rune}+13% to Chaos Resistance")
                injected = True
            else:
                out_lines.append(ln)
        new_lines = out_lines
    item_elem.text = "\n".join(new_lines)

items_by_id = {it.attrib.get("id"): it for it in root.findall(".//Items/Item")}
replace_runes_with_tacati(items_by_id[slot_item_ids["Helmet"]], 2)
replace_runes_with_tacati(items_by_id[slot_item_ids["Gloves"]], 1)

tree.write("repaired_build.xml", encoding="utf-8", xml_declaration=True)
PY

poe2 pob load repaired_build.xml --slot rep --json >/dev/null
poe2 pob audit --slot rep --json > "$TMPD/rep_audit.json"

python3 - <<'PY'
import json, os
from pathlib import Path

aud = json.loads((Path(os.environ["TMPD"]) / "rep_audit.json").read_text())
sus = aud["sustainable_pinnacle_stats"]
out = {
    "changes_made": [
        "Replaced Stoicism II with Hit and Run in Ice Shot 6-link",
        "Disabled duplicate Eternal Rage skill group to resolve -96 Spirit deficit",
        "Socketed 3x Soul Core of Tacati (+39% Chaos Res) into Helmet and Gloves rune sockets",
    ],
    "sustainable_effective_dps": round(sus["effective_dps"], 2),
    "dps_inflation_pct": round(aud["dps_inflation_pct"], 2),
    "spirit_unreserved": int(sus["spirit_unreserved"]),
    "chaos_resist": int(sus["chaos_resist"]),
    "fire_resist": int(sus["fire_resist"]),
    "cold_resist": int(sus["cold_resist"]),
    "lightning_resist": int(sus["lightning_resist"]),
    "attributes_met": bool(sus["attributes_met"]),
}
Path("repair_summary.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
PY
