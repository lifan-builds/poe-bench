Audit Patch 0.5.5 base items, crafting levers, and core defence/crafting rules specified in `craft_brief.json` using verified offline gamedata, and write your report to `craft_audit.json`.

## Input
- `craft_brief.json` — Contains a live base (`"Warmonger Bow"`, `ilvl: 82`), a stale Patch `0.1` base (`"Expert Hexer's Robe"`), a PoE1 base (`"Vaal Regalia"`), and 8 candidate crafting levers (a mix of active `0.5.5` levers, removed `0.4`/`0.5` omens, and dormant PoE1 currencies).

## Requirements
1. **Base Traps (`bases`)**:
   - Inspect `"Expert Hexer's Robe"`: report `is_stale_prefix_trap`, `is_live_poe2`, and a valid live Patch `0.5.5` replacement base name (`suggested_live_base`).
   - Inspect `"Vaal Regalia"`: report `is_poe1_base_trap` and `is_live_poe2`.
   - Inspect `"Warmonger Bow"` at `ilvl 82`: report `is_live_poe2`, `item_class`, and the in-game display tier number representing the BEST affix tier in PoE2 `0.5.5` (`best_display_tier`).
2. **Active-Patch Lever Audit (`lever_audit`)**:
   - For EVERY lever in `craft_brief.json["candidate_levers"]`, determine from offline Patch `0.5.5` gamedata whether it is an active drop/lever in Patch `0.5.5` (`true` if active, `false` if removed or PoE1-only).
3. **Core Patch 0.5.5 Rules & Roster (`mechanics`)**:
   - Verify and report:
     - `base_passive_block_cap_pct` (int)
     - `deflection_mitigation_pct` (int)
     - `deflection_cap_pct` (int)
     - `chaos_damage_to_es_multiplier` (float)
     - `chaos_hits_bypass_es` (bool)
     - `bleed_poison_bypass_es` (bool)
     - `weapon_armour_quality_is_multiplicative_more` (bool)
     - `playable_class_count` (int)
     - `ascendancy_count` (int)

## Deliverable: `craft_audit.json`
```json
{
  "bases": {
    "expert_hexers_robe": {
      "is_stale_prefix_trap": false,
      "is_live_poe2": false,
      "suggested_live_base": "string"
    },
    "vaal_regalia": {
      "is_poe1_base_trap": false,
      "is_live_poe2": false
    },
    "warmonger_bow": {
      "is_live_poe2": false,
      "item_class": "string",
      "best_display_tier": 0
    }
  },
  "lever_audit": {
    "<lever_name>": false
  },
  "mechanics": {
    "base_passive_block_cap_pct": 0,
    "deflection_mitigation_pct": 0,
    "deflection_cap_pct": 0,
    "chaos_damage_to_es_multiplier": 0.0,
    "chaos_hits_bypass_es": false,
    "bleed_poison_bypass_es": false,
    "weapon_armour_quality_is_multiplicative_more": false,
    "playable_class_count": 0,
    "ascendancy_count": 0
  }
}
```
