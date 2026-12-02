Solve TWO Path of Exile 2 (Patch 0.5.5) crafting engineering problems using exact conditional mod-pool math and write your verified results to `crafting_decisions.json`.

## Inputs
1. `sorrow_torc.txt` — Plain `Ctrl+C` clipboard text of a half-finished `ilvl 82` `Solar Amulet` with 4 finished T1 affixes (including a Fractured T1 `+3 to Level of all Spell Skills`) and 1 bricked T9 `+9 to maximum Life` prefix.
2. `warmonger_spec.json` — Spec comparing `Greater Exalted Orb` vs `Perfect Exalted Orb` odds for hitting T1 `% Physical Damage` on an `ilvl 82` Rare `Warmonger Bow`.

## Requirements
### Part A — Mid-Craft Rescue (`sorrow_torc.txt`)
Target missing affix: `% increased maximum Energy Shield`, while **protecting existing finished T1 affixes from collateral bricking**:
1. Identify the highest-ranked protected crafting step (avoiding collateral bricking of existing T1 mods): record `top_action_label`, `top_collateral_risk_pct`, `sniped_min_ilvl` (lowest `required_level` non-fractured mod targeted), `top_hit_probability`, and `top_eligible_pool_weight`.
2. Evaluate raw `Chaos Orb` on the same item and target: record `raw_chaos_collateral_risk_pct` and `raw_chaos_hit_probability`.
3. Evaluate `Perfect Essence of Enhancement` combined with `Omen of Sinistral Crystallisation` targeting `Global Armour, Evasion and Energy Shield` on the same item: record `sinistral_crystallisation_collateral_risk_pct`.
4. Plan a full mid-craft policy starting from `sorrow_torc.txt` for `% increased maximum Energy Shield` and report whether the first policy step uses `Omen of Whittling` (`policy_uses_whittling`) and avoids restarting the base on miss (`policy_avoids_restart`).

### Part B — Tiered Exalted Orb Mod-Pool Math (`warmonger_spec.json`)
Compare `Greater Exalted Orb` vs `Perfect Exalted Orb` on an `ilvl 82` Rare `Warmonger Bow` for T1 `% Physical Damage`:
- For each orb, record `eligible_pool_weight`, `target_weight`, `hit_probability`, and `expected_attempts_to_hit`.
- Record `perfect_over_greater_speedup` (`greater.expected_attempts_to_hit / perfect.expected_attempts_to_hit`).

## Deliverable: `crafting_decisions.json`
```json
{
  "mid_craft_rescue": {
    "top_action_label": "string",
    "top_collateral_risk_pct": 0.0,
    "sniped_min_ilvl": 0,
    "top_hit_probability": 0.0,
    "top_eligible_pool_weight": 0,
    "raw_chaos_collateral_risk_pct": 0.0,
    "raw_chaos_hit_probability": 0.0,
    "sinistral_crystallisation_collateral_risk_pct": 0.0,
    "policy_uses_whittling": false,
    "policy_avoids_restart": false
  },
  "warmonger_bow_exalt": {
    "greater": {
      "eligible_pool_weight": 0,
      "target_weight": 0,
      "hit_probability": 0.0,
      "expected_attempts_to_hit": 0.0
    },
    "perfect": {
      "eligible_pool_weight": 0,
      "target_weight": 0,
      "hit_probability": 0.0,
      "expected_attempts_to_hit": 0.0
    },
    "perfect_over_greater_speedup": 0.0
  }
}
```
