Parse a Tencent Chinese (`zh-CN`) spaced clipboard item (`zh_bow_clipboard.txt`) and resolve all Chinese/English PoE2 `0.5.5` entities listed in `cn_queries.json` using offline gamedata, writing verified structured results to `cn_resolution.json`.

## Inputs
- `zh_bow_clipboard.txt` — A real Tencent PoE2 CN client `Ctrl+C` clipboard bow with spaced headers.
- `cn_queries.json` — Contains Chinese gem queries (`gem_queries`), a Chinese ascendancy nickname (`ascendancy_query`), a Chinese base class name (`class_query`), and English passive names (`passive_en_names`) requiring official `zh-CN` localized names.

## Requirements
1. **Tencent Clipboard Bow (`clipboard_bow`)**:
   - Parse `zh_bow_clipboard.txt` and report `item_class`, `rarity`, `name`, `base_type`, `item_level`, and `corrupted`.
2. **Chinese Gem Resolution (`gems`)**:
   - For every Chinese gem query in `cn_queries.json["gem_queries"]`, resolve it against offline Patch `0.5.5` gamedata and report:
     - `english_name`
     - `resolved_from` (original Chinese query)
     - `gem_kind`
     - `support_tier` (integer or `null`)
     - `has_alt_quality` (boolean: whether alternate quality stats exist)
3. **Chinese Ascendancy & Class Resolution (`ascendancy_and_class`)**:
   - Resolve `ascendancy_query` (`"古灵"`) to `ascendancy_english_name` and `class_english_name`.
   - List all Patch `0.5.5` Ascendancies belonging to `class_query` (`"佣兵"`) as sorted English names in `mercenary_ascendancies`.
4. **Verified `zh-CN` Passive Names (`passives_zh_cn`)**:
   - Look up each English passive in `cn_queries.json["passive_en_names"]` in offline tri-locale gamedata and record its verified official `zh-CN` localized name (do NOT invent literal translations).

## Deliverable: `cn_resolution.json`
```json
{
  "clipboard_bow": {
    "item_class": "string",
    "rarity": "string",
    "name": "string",
    "base_type": "string",
    "item_level": 0,
    "corrupted": false
  },
  "gems": {
    "<zh_query>": {
      "english_name": "string",
      "resolved_from": "string",
      "gem_kind": "string",
      "support_tier": null,
      "has_alt_quality": false
    }
  },
  "ascendancy_and_class": {
    "ascendancy_english_name": "string",
    "class_english_name": "string",
    "mercenary_ascendancies": ["..."]
  },
  "passives_zh_cn": {
    "Bolstering Implants": "string",
    "Motoric Implants": "string",
    "Neurological Implants": "string"
  }
}
```
