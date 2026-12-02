Run a Hardcore Pinnacle survival audit and an offline Rune/Soul Core resist optimization on `amazon_ice_shot.xml`, and write the unified plan to `hc_plan.json`.

## Input
- `amazon_ice_shot.xml` — Level 97 Amazon Ice Shot PoB2 XML build.

## Requirements
1. Perform a Hardcore Pinnacle rip audit on `amazon_ice_shot.xml` and report:
   - Dewatered Pinnacle Max Hits: `physical`, `fire`, `cold`, `lightning`, `chaos`.
   - `chaos_es_effective_pool`, `bleed_poison_life_pool`, `has_chaos_inoculation`, `pinnacle_ready`, and Patch `0.5.5` per-point Gold respec cost (`respec_gold_per_point`).
   - Top 2 reachable defensive passives (`top_2_defensive_passives`: each with `name`, `path_dist`, `ehp_pct`, `respec_gold_cost`).
   - All critical rip risk IDs (`critical_rip_risk_ids`, where severity is `"critical"`).
2. Solve the build's Armour/Weapon Rune & Soul Core resist tetris using offline pricing and the default balanced objective, reporting:
   - `total_available_sockets`, `armour_sockets`, `weapon_sockets`, `chaos_resist_deficit_before`.
   - `tacati_socket_count`: total sockets allocated to `Soul Core of Tacati` across all equipment slots.
   - `all_recommendations_overwritable`: whether every recommended socket swap can overwrite in place.
   - PoB2-verified swap deltas: `pob_verified_dps_delta`, `pob_verified_ehp_delta`, and resulting `chaos_resist_after`.

## Deliverable: `hc_plan.json`
```json
{
  "max_hits": {
    "physical": 0.0,
    "fire": 0.0,
    "cold": 0.0,
    "lightning": 0.0,
    "chaos": 0.0
  },
  "chaos_es_effective_pool": 0.0,
  "bleed_poison_life_pool": 0.0,
  "has_chaos_inoculation": false,
  "pinnacle_ready": false,
  "respec_gold_per_point": 0,
  "critical_rip_risk_ids": ["..."],
  "top_2_defensive_passives": [
    {"name": "string", "path_dist": 0, "ehp_pct": 0.0, "respec_gold_cost": 0}
  ],
  "rune_plan": {
    "total_available_sockets": 0,
    "armour_sockets": 0,
    "weapon_sockets": 0,
    "chaos_resist_deficit_before": 0.0,
    "tacati_socket_count": 0,
    "all_recommendations_overwritable": false,
    "pob_verified_dps_delta": 0.0,
    "pob_verified_ehp_delta": 0.0,
    "chaos_resist_after": 0.0
  }
}
```
