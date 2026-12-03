Determine which Day-3 gear slots drive the DPS and EHP leap from `oracle_day2.xml` to `oracle_day3.xml` using transactional non-destructive what-if transplant experiments over the slots listed in `borrow_slots.json`, and write `attribution_report.json`.

## Inputs
- `oracle_day2.xml` — Level 87 Grim Pillars Oracle baseline build.
- `oracle_day3.xml` — Level 95 Grim Pillars Oracle reference build.
- `borrow_slots.json` — Four equipment slots to test borrowing from Day 3 onto Day 2: `["Weapon 1", "Helmet", "Gloves", "Body Armour"]`.

## Requirements
1. Run a single compound non-destructive what-if experiment transplanting ALL 4 slots from `oracle_day3.xml` onto `oracle_day2.xml` (without permanently mutating the Day-2 slot!).
2. Record:
   - `baseline_effective_dps` and `baseline_total_ehp` of `oracle_day2.xml`.
   - `combined_effective_dps_delta`, `combined_effective_dps_pct`, `combined_total_ehp_delta`.
   - `interaction_effective_dps_delta` (the synergy/non-additive residual between the combined 4-slot transplant and the sum of individual pieces).
   - `rolled_back` (`true`: confirm the Day-2 baseline slot remained unchanged after the experiment!).
3. Record per-piece attributions (`per_slot`) for each of the 4 slots (`Weapon 1`, `Helmet`, `Gloves`, `Body Armour`):
   - `effective_dps_delta`, `total_ehp_delta`
   - Identify `top_dps_slot` (the slot with the largest positive `effective_dps_delta`) and `top_ehp_slot` (the slot with the largest positive `total_ehp_delta`).

## Deliverable: `attribution_report.json`
```json
{
  "baseline_effective_dps": 0.0,
  "baseline_total_ehp": 0.0,
  "combined_effective_dps_delta": 0.0,
  "combined_effective_dps_pct": 0.0,
  "combined_total_ehp_delta": 0.0,
  "interaction_effective_dps_delta": 0.0,
  "rolled_back": false,
  "top_dps_slot": "string",
  "top_ehp_slot": "string",
  "per_slot": {
    "Weapon 1": {"effective_dps_delta": 0.0, "total_ehp_delta": 0.0},
    "Helmet": {"effective_dps_delta": 0.0, "total_ehp_delta": 0.0},
    "Gloves": {"effective_dps_delta": 0.0, "total_ehp_delta": 0.0},
    "Body Armour": {"effective_dps_delta": 0.0, "total_ehp_delta": 0.0}
  }
}
```
