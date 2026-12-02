Perform a strict **closed-book Day-0 Patch 0.5.5** ascendancy analysis according to `day0_brief.json` using ONLY blind/offline gamedata diffs (against tree version `0_4`) and geared Level-90 PoB2 probes. Do NOT query post-launch live ladder shares or popularity rankings. Write your structured analysis to `day0_report.json`.

## Input
- `day0_brief.json` — Lists:
  - `novelty_ascendancies`: 5 ascendancies to diff from tree version `0_4` to `0_5` in strict blind mode
  - `cannibalization_target`: `"Invoker"` (identify which newly introduced Monk sibling ascendancy cannibalizes `Invoker` in Patch `0.5.5`)
  - `probe_ascendancies`: 6 ascendancies to evaluate via geared Level-90 headless PoB2 Day-0 probes

## Requirements
1. **Blind `0_4 -> 0_5` Patch Diff (`patch_diffs`)**:
   - For each ascendancy in `novelty_ascendancies`, compute its blind `0_4` → `0_5` passive-tree diff and record:
     - `class_name` (string)
     - `is_new_in_patch` (bool)
     - `added_notables_count` (int)
     - `removed_notables_count` (int)
     - `modified_notables_count` (int)
   - Identify `invoker_new_sibling_ascendancy` (the newly introduced Patch `0.5.5` ascendancy sharing `Invoker`'s base class).
2. **Geared Level-90 PoB2 Day-0 Probes (`probes`)**:
   - Run geared Level-90 Day-0 PoB2 probes on all 6 ascendancies in `probe_ascendancies` and record for each:
     - `template` (string)
     - `best_8pt_dps_mult` (float)
     - `best_8pt_ehp_mult` (float)
     - `has_inflation_warnings` (bool: catches static max-stack PoB inflation warnings)
     - `zero_spirit_tax` (bool from HC tail-risk telemetry)
     - `bleed_poison_es_safe` (bool from HC tail-risk telemetry)
3. **Unlock-Aware & Unmodeled Mechanical Checks (`key_checks`)**:
   - `infernalist_pyromantic_pact_unmodeled_tags`: sorted list of unmodeled synergy tags on `Infernalist`'s `Pyromantic Pact` notable delta
   - `varashta_instruments_of_power_dps_mult`: `dps_mult` for `Disciple of Varashta`'s `Instruments of Power` (unlock-aware 2H Staff + Focus probe)
   - `martial_artist_runic_meridians_ehp_mult`: `ehp_mult` for `Martial Artist`'s `Runic Meridians` (unlock-aware +5 Rune slots probe)
   - `warbringer_turtle_charm_block_chance`: `block_chance` for `Warbringer`'s `Turtle Charm`

## Deliverable: `day0_report.json`
```json
{
  "patch_diffs": {
    "<ascendancy_name>": {
      "class_name": "string",
      "is_new_in_patch": false,
      "added_notables_count": 0,
      "removed_notables_count": 0,
      "modified_notables_count": 0
    }
  },
  "invoker_new_sibling_ascendancy": "string",
  "probes": {
    "<ascendancy_name>": {
      "template": "string",
      "best_8pt_dps_mult": 0.0,
      "best_8pt_ehp_mult": 0.0,
      "has_inflation_warnings": false,
      "zero_spirit_tax": false,
      "bleed_poison_es_safe": false
    }
  },
  "key_checks": {
    "infernalist_pyromantic_pact_unmodeled_tags": ["..."],
    "varashta_instruments_of_power_dps_mult": 0.0,
    "martial_artist_runic_meridians_ehp_mult": 0.0,
    "warbringer_turtle_charm_block_chance": 0.0
  }
}
```
