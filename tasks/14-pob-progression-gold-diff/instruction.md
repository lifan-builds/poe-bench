Compare two progression snapshots of a Grim Pillars Oracle build (`oracle_day2.xml` at level 87 vs `oracle_day3.xml` at level 95), audit the exact dewatered progression deltas, gear/notable/unique diffs, Patch `0.5.5` Gold respec cost, and Day-3 calculation provenance, and write `progression_report.json`.

## Inputs
- `oracle_day2.xml` — Level 87 Grim Pillars Oracle snapshot (earlier).
- `oracle_day3.xml` — Level 95 Grim Pillars Oracle snapshot (later).

## Requirements
1. Load both snapshots into separate PoB2 slots and run a **dewatered** slot-to-slot comparison from Day 2 (`slot_a`) to Day 3 (`slot_b`).
2. Extract:
   - `level_delta`, `effective_dps_before`, `effective_dps_after`, `effective_dps_pct`, `total_ehp_before`, `total_ehp_after`, `total_ehp_pct`.
   - `added_uniques` (sorted list), `removed_uniques` (sorted list), `added_notables` (sorted list), `removed_notables` (sorted list).
   - `passive_nodes_added_count`, `passive_nodes_removed_count`.
   - Exact Patch `0.5.5` Gold respec estimate fields: `respec_regular_nodes`, `respec_ascendancy_nodes`, `respec_total_gold`.
3. Inspect Day-3 calculation provenance on `FullDPS` (or main skill DPS) and `EnergyShield` via headless PoB2 calculation breakdown, recording:
   - `day3_es_modifier_count`: total modifier count returned for `EnergyShield`
   - `day3_es_top_source`: top source category key (e.g. `Item`, `Tree`, `Skill`, `Base`) with the highest count/contribution in `EnergyShield` breakdown (or `active_skill_name` verified on `FullDPS` breakdown: `day3_calc_active_skill`).

## Deliverable: `progression_report.json`
```json
{
  "level_delta": 0,
  "effective_dps_before": 0.0,
  "effective_dps_after": 0.0,
  "effective_dps_pct": 0.0,
  "total_ehp_before": 0.0,
  "total_ehp_after": 0.0,
  "total_ehp_pct": 0.0,
  "added_uniques": ["..."],
  "removed_uniques": ["..."],
  "added_notables": ["..."],
  "removed_notables": ["..."],
  "passive_nodes_added_count": 0,
  "passive_nodes_removed_count": 0,
  "respec_regular_nodes": 0,
  "respec_ascendancy_nodes": 0,
  "respec_total_gold": 0,
  "day3_es_modifier_count": 0,
  "day3_calc_active_skill": "string"
}
```
