Optimize the already-full 5-support `Ice Shot` link in `amazon_ice_shot.xml`, apply the winning legal single-support replacement to produce a verified `upgraded_build.xml`, and write `swap_result.json`.

## Input
- `amazon_ice_shot.xml` — Amazon Ice Shot build whose main skill group already has all 5 support sockets filled.

## Requirements
1. Find the best legal single-support replacement on the main `Ice Shot` link under dewatered Pinnacle Boss conditions (replacing the weakest existing support rather than adding an illegal 6th support).
2. Identify:
   - Which currently socketed support gem is replaced (`replaced_gem`).
   - The #1 winning support gem (`top_candidate_gem`, `top_candidate_gem_id`, `dps_before`, `dps_after`, `dps_pct`, `top_attributes_met_after`).
   - `Elemental Focus`'s swap `elemental_focus_dps_pct` and `elemental_focus_attributes_met` among the top candidates.
3. Produce **`upgraded_build.xml`** in the workspace by actually replacing the weakest support gem in the `Ice Shot` skill group with the #1 winning support gem (using its verified PoB2 `gemId` and `nameSpec`, with no stale `skillId`/`variantId` attributes left behind from the replaced gem).
4. Verify `upgraded_build.xml` in headless PoB2 to confirm:
   - The `Ice Shot` link remains a legal 6-link (1 active + 5 supports).
   - Character attribute requirements remain satisfied.
   - The recalculated sustainable Pinnacle effective DPS (`verified_upgraded_sustainable_dps`) matches the predicted `dps_after`.

## Deliverables
1. `upgraded_build.xml`
2. `swap_result.json`:
```json
{
  "active_skill": "Ice Shot",
  "replaced_gem": "string",
  "top_candidate_gem": "string",
  "top_candidate_gem_id": "string",
  "dps_before": 0.0,
  "dps_after": 0.0,
  "dps_pct": 0.0,
  "top_attributes_met_after": false,
  "elemental_focus_dps_pct": 0.0,
  "elemental_focus_attributes_met": false,
  "verified_upgraded_sustainable_dps": 0.0
}
```
