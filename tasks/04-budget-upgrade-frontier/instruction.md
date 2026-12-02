Compute the exact PoB2-verified fixed-budget gear upgrade frontier across TWO progression snapshots of a Grim Pillars Oracle character (`oracle_day2.xml` at level 87 and `oracle_day3.xml` at level 95) over the archived instant-buyout shortlist in `offers.json`, and write `upgrade_frontier.json`.

## Inputs
- `oracle_day2.xml` — Level 87 Grim Pillars Oracle build snapshot.
- `oracle_day3.xml` — Level 95 Grim Pillars Oracle build snapshot.
- `offers.json` — 6 archived instant-buyout trade listings spanning Ring 1, Amulet, Body Armour, and Weapon 1 (with mixed Exalted/Chaos prices and Gold fees).

## Requirements
1. Evaluate complete feasible gear combinations from `offers.json` at Exalted budget ceilings `[1, 100, 265]` for THREE scenarios:
   - `day2_dps`: `oracle_day2.xml` optimizing effective DPS
   - `day2_defence`: `oracle_day2.xml` optimizing total EHP (defence)
   - `day3_dps`: `oracle_day3.xml` optimizing effective DPS
2. Every winning basket must preserve all build feasibility constraints (no fire/cold/lightning/chaos resistance or total EHP regression below baseline, plus attribute, Spirit, mana-payable, slot, and level requirements). Keeping current gear (`[]`) must win whenever no affordable purchase is feasible.
3. For each scenario and each budget cap (`"1"`, `"100"`, `"265"`), report:
   - `picks`: sorted list of winning offer `label` strings (`[]` when keeping current gear wins)
   - `spent_exalted`: exact Exalted-equivalent spend
   - `gold_fee`: sum of Gold fees across selected picks (`int`)
   - `effective_dps`: resulting Grim Pillars effective DPS
   - `total_ehp`: resulting total EHP
4. Separately evaluate equipping `Hate Scratch Attuned Wand` directly onto `oracle_day3.xml` and record the exact DPS change in `day3_hate_scratch_dps_delta`.

## Deliverable: `upgrade_frontier.json`
```json
{
  "day2_dps": {
    "1": {"picks": ["..."], "spent_exalted": 0.0, "gold_fee": 0, "effective_dps": 0.0, "total_ehp": 0.0},
    "100": {"picks": ["..."], "spent_exalted": 0.0, "gold_fee": 0, "effective_dps": 0.0, "total_ehp": 0.0},
    "265": {"picks": ["..."], "spent_exalted": 0.0, "gold_fee": 0, "effective_dps": 0.0, "total_ehp": 0.0}
  },
  "day2_defence": { "...same 3 budget keys..." },
  "day3_dps": { "...same 3 budget keys..." },
  "day3_hate_scratch_dps_delta": 0.0
}
```
