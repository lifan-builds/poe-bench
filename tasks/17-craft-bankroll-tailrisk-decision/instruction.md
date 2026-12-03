Analyze the three Path of Exile 2 (Patch 0.5.5) crafting scenarios defined in `craft_scenarios.json` (with item files `fractured_low_amulet.txt` and `sorrow_torc.txt`) using exact offline mod-pool math and gamedata, and write your decisions to `craft_policy_report.json`.

## Inputs
- `craft_scenarios.json` — Defines Scenarios A, B, and C.
- `fractured_low_amulet.txt` — A Rare `ilvl 82` `Solar Amulet` with a **fractured** `req_lvl=1` Life mod (`+12 to maximum Life (fractured)`), a non-fractured low-level `+1 to Level of all Spell Skills` brick (`req_lvl=10`), and a T1 `+85 to maximum Energy Shield` (`req_lvl=80`).
- `sorrow_torc.txt` — Half-finished multi-T1 `Solar Amulet`.

## Requirements
### Scenario A — Fractured Precedence with `Omen of Whittling`
Evaluate `Greater Chaos Orb` + `Omen of Whittling` on `fractured_low_amulet.txt` targeting `Cast Speed` while protecting existing high-tier / fractured mods:
- `whittling_ignores_fractured_lvl1` (bool: whether Whittling skips the fractured `req_lvl=1` Life mod)
- `sniped_min_ilvl` (int: exact `min_ilvl` removed by Whittling)
- `collateral_risk_pct` (float: exact collateral brick probability %)
- `hit_probability` (float)

### Scenario B — Bankroll & Tail-Risk Buy-vs-Craft Verdict (Offline Prices)
Evaluate crafting T1 `% Physical Damage` on an `ilvl 82` `Warmonger Bow` using offline currency prices against `buy_price_exalted = 10.0` with `player_bankroll_exalted = 15.0`:
- `recommendation` (string: `"buy"` or `"craft"`)
- `expected_attempts_perfect_exalt` (float: exact expected attempts for `Perfect Exalted Orb` on a Rare `ilvl 82` `Warmonger Bow`)
- `buy_cheaper_than_expected_craft` (bool)

### Scenario C — Patch 0.5.5 Omen Side & Legality Verification
Verify from offline gamedata:
- `sinistral_targets_side` (`"prefix"` or `"suffix"`)
- `dextral_targets_side` (`"prefix"` or `"suffix"`)
- `homogenising_active_in_0_5_5` (bool)
- `recombinator_active_in_0_5_5` (bool)

## Deliverable: `craft_policy_report.json`
```json
{
  "scenario_a": {
    "whittling_ignores_fractured_lvl1": false,
    "sniped_min_ilvl": 0,
    "collateral_risk_pct": 0.0,
    "hit_probability": 0.0
  },
  "scenario_b": {
    "recommendation": "string",
    "expected_attempts_perfect_exalt": 0.0,
    "buy_cheaper_than_expected_craft": false
  },
  "scenario_c": {
    "sinistral_targets_side": "string",
    "dextral_targets_side": "string",
    "homogenising_active_in_0_5_5": false,
    "recombinator_active_in_0_5_5": false
  }
}
```
