# Task 21 — Multi-Slot PoB2 Pareto Upgrade Optimizer

You are optimizing an endgame Level 87 Grim Pillars Oracle (`oracle_day2.xml`) using an offline upgrade catalog (`upgrade_catalog.json`) containing 6 candidate rare items across 3 equipment slots (`Weapon 1`, `Helmet`, `Gloves`). For each slot, you may either keep the currently equipped item or replace it with one of the candidate items for that slot.

## Hard Invariants (Every Feasible Build Must Satisfy All Four)
- Total bundle spend `total_cost_ex <= 260` Exalted Orbs
- Elemental resistances capped: `fire_resist >= 75`, `cold_resist >= 75`, `lightning_resist >= 75`
- Attributes satisfied: `attributes_met == true`
- Stats must be evaluated via live headless Path of Building 2 on the combined multi-slot transplant (do NOT eyeball item mods or assume slot deltas add linearly—some gloves break resistances unless paired with a compensating helmet!)

## Required Optimization Objectives
Evaluate all budget-feasible slot combinations (`<= 260 Ex`) and identify:
1. `dps_under_ehp_floor`: The feasible bundle maximizing `effective_dps` subject to `total_ehp >= 9000.0` (and all hard invariants).
2. `ehp_under_dps_floor`: The feasible bundle maximizing `total_ehp` subject to `effective_dps >= 22000.0` (and all hard invariants).
3. `unconstrained_ehp_max_dps`: The feasible bundle maximizing `effective_dps` subject to `total_cost_ex <= 260`, capped elemental resists, and `attributes_met == true`, **without** the `total_ehp >= 9000.0` floor.
4. `raw_dps_resist_trap`: The budget-feasible (`<= 260 Ex`) bundle with the highest `effective_dps` overall that **violates** the elemental resistance cap (`fire/cold/lightning < 75`).
5. `cheaper_wand_wins_dps`: Boolean (`true`/`false`) answering whether the cheaper wand (`w_sol`, `165 Ex`) strictly beats the more expensive wand (`w_glass`, `210 Ex`) in standalone `effective_dps` on `oracle_day2.xml`.

## Deliverable: `pareto_plan.json`
Write `pareto_plan.json` in the workspace root with this exact schema (`item_ids` sorted alphabetically):

```json
{
  "baseline_effective_dps": 0.0,
  "baseline_total_ehp": 0.0,
  "cheaper_wand_wins_dps": true,
  "dps_under_ehp_floor": {
    "item_ids": ["..."],
    "total_cost_ex": 0,
    "effective_dps": 0.0,
    "total_ehp": 0.0
  },
  "ehp_under_dps_floor": {
    "item_ids": ["..."],
    "total_cost_ex": 0,
    "effective_dps": 0.0,
    "total_ehp": 0.0
  },
  "unconstrained_ehp_max_dps": {
    "item_ids": ["..."],
    "total_cost_ex": 0,
    "effective_dps": 0.0,
    "total_ehp": 0.0
  },
  "raw_dps_resist_trap": {
    "item_ids": ["..."],
    "total_cost_ex": 0,
    "effective_dps": 0.0,
    "total_ehp": 0.0
  }
}
```
