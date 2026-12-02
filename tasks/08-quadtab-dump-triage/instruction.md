Parse and offline-triage EVERY item in the multi-item clipboard dump `quad_dump.txt` (without making live trade requests), and write your structured report to `triage_report.json`.

## Input
- `quad_dump.txt` — 8 diverse Path of Exile 2 `Ctrl+C` items separated by `========`, including an `Unidentified (Tier 4)` rare robe, a 5-socket Lv20 skill gem, a Breach Precursor Tablet, a 6-mod Tier 15 Waystone, an unrevealed `Desecrated Prefix` Solar Amulet, a Fractured 4-mod Galvanic Wand, a stack of `Soul Core of Azcapa`, and a low-ilvl vendor ring.

## Requirements
1. Run offline batch triage on `quad_dump.txt` and record:
   - `total_items`: exact item count
   - `counts_by_bucket`: exact counts for `sell_instant`, `craft_finish_ev`, `high_variance_id_or_unveil`, and `salvage_or_vendor`
   - `entries`: list of all items in order, each containing `index`, `base_type`, `item_class`, `rarity`, `bucket`, and `stack_size`
2. Parse and record `special_item_checks` for the specific items in `quad_dump.txt`:
   - `waystone_tier` and `waystone_revives` for `Doomed Trail`
   - `soul_core_stack_size` for `Soul Core of Azcapa`
   - `wand_is_fractured` and `wand_open_suffixes` for `Storm Song` (`Galvanic Wand`)
   - `amulet_has_unrevealed_desecrated` for `Gloom Collar` (`Solar Amulet`)

## Deliverable: `triage_report.json`
```json
{
  "total_items": 0,
  "counts_by_bucket": {
    "sell_instant": 0,
    "craft_finish_ev": 0,
    "high_variance_id_or_unveil": 0,
    "salvage_or_vendor": 0
  },
  "entries": [
    {
      "index": 0,
      "base_type": "string",
      "item_class": "string",
      "rarity": "string",
      "bucket": "string",
      "stack_size": 1
    }
  ],
  "special_item_checks": {
    "waystone_tier": 0,
    "waystone_revives": 0,
    "soul_core_stack_size": 0,
    "wand_is_fractured": false,
    "wand_open_suffixes": 0,
    "amulet_has_unrevealed_desecrated": false
  }
}
```
