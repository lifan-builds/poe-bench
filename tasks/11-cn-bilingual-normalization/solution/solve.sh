#!/usr/bin/env bash
set -euo pipefail

python3 - <<'PY'
import json, subprocess
from pathlib import Path

def run_json(args: list[str]):
    return json.loads(subprocess.check_output(["poe2", *args, "--json"], text=True))

q = json.loads(Path("cn_queries.json").read_text(encoding="utf-8"))
bow = run_json(["trade", "parse", "--file", "zh_bow_clipboard.txt"])

gems = {}
for gq in q["gem_queries"]:
    g = run_json(["wiki", "gem", gq])
    gems[gq] = {
        "english_name": g["name"],
        "resolved_from": g.get("resolved_from") or gq,
        "gem_kind": g["gem_kind"],
        "support_tier": g.get("support_tier"),
        "has_alt_quality": bool(g.get("alt_quality_stats")),
    }

asc = run_json(["wiki", "ascendancy", q["ascendancy_query"], "--blind"])
cls_ascs = run_json(["wiki", "ascendancy", "--class", q["class_query"], "--blind"])

passives = {}
for en in q["passive_en_names"]:
    sr = run_json(["wiki", "search", en, "--limit", "5"])
    zh = ""
    for item in sr.get("results", []):
        if item.get("title") == en and item.get("kind") == "passive":
            zh = (item.get("metadata") or {}).get("locales", {}).get("zh-CN", "")
            break
    passives[en] = zh

out = {
    "clipboard_bow": {
        "item_class": bow["item_class"],
        "rarity": bow["rarity"],
        "name": bow["name"],
        "base_type": bow["base_type"],
        "item_level": int(bow.get("item_level") or 0),
        "corrupted": bool(bow.get("corrupted")),
    },
    "gems": gems,
    "ascendancy_and_class": {
        "ascendancy_english_name": asc["primary"]["name"],
        "class_english_name": asc["primary"]["class_name"],
        "mercenary_ascendancies": sorted(a["name"] for a in cls_ascs.get("ascendancies", [])),
    },
    "passives_zh_cn": passives,
}
Path("cn_resolution.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
PY
