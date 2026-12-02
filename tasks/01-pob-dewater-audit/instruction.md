Audit TWO Path of Exile 2 (Patch 0.5.5) Path of Building 2 XML builds in the workspace and write your verified analysis to `audit_report.json`.

## Inputs
1. `amazon_ice_shot.xml` — An Amazon Ice Shot build with configured combat conditions, Spirit reservations, and defensive gaps.
2. `gemling_totem_verglas.xml` — A Gemling Legionnaire build with `Adaptive Capability`, `Eternal Rage`, `Lavianga's Spirits`, a Spell Totem + Arc link (skill group 1), and a Frostbolt + Verglas link (skill group 4).

## Requirements
1. Do NOT trust cached `<PlayerStat>` headers in the XML; recalculate and dewater both builds using the headless PoB2 engine in `poe2`.
2. For `amazon_ice_shot.xml`:
   - Report `main_skill`, raw configured effective DPS (`raw_effective_dps`), sustainable Pinnacle effective DPS (`sustainable_effective_dps`), `dps_inflation_pct`, and `ehp_inflation_pct`.
   - Identify the single stripped flag causing the largest positive DPS inflation (`top_dps_culprit_flag`, `top_dps_culprit_pct`) and the single stripped flag causing the largest positive EHP inflation (`top_ehp_culprit_flag`, `top_ehp_culprit_pct`).
   - Report sustainable `spirit_total`, `spirit_reserved`, `spirit_unreserved`, `phys_max_hit`, and `chaos_resist`.
   - Determine whether `multiplierRage` and `Flask 2` (`Lavianga's Spirits`) were stripped (`rage_stripped`, `lavianga_stripped`).
3. For `gemling_totem_verglas.xml`:
   - Evaluate skill group `1` (`Spell Totem` + `Arc`): report `group1_attributes_met`, `group1_mana_sustainable`, `group1_rage_stripped`, and `group1_lavianga_stripped`.
   - Evaluate skill group `4` (`Frostbolt` + `Verglas`): capture all `group4_warning_codes` and report whether `unmodeled_verglas_crystal_life` is surfaced (`group4_has_verglas_warning`).

## Deliverable: `audit_report.json`
```json
{
  "amazon_ice_shot": {
    "main_skill": "string",
    "raw_effective_dps": 0.0,
    "sustainable_effective_dps": 0.0,
    "dps_inflation_pct": 0.0,
    "ehp_inflation_pct": 0.0,
    "top_dps_culprit_flag": "string",
    "top_dps_culprit_pct": 0.0,
    "top_ehp_culprit_flag": "string",
    "top_ehp_culprit_pct": 0.0,
    "spirit_total": 0,
    "spirit_reserved": 0,
    "spirit_unreserved": 0,
    "phys_max_hit": 0.0,
    "chaos_resist": 0,
    "rage_stripped": false,
    "lavianga_stripped": false
  },
  "gemling_totem_verglas": {
    "group1_attributes_met": false,
    "group1_mana_sustainable": false,
    "group1_rage_stripped": false,
    "group1_lavianga_stripped": false,
    "group4_warning_codes": ["..."],
    "group4_has_verglas_warning": false
  }
}
```
