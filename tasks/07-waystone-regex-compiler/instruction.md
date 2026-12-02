Compile verified `<=50`-character Path of Exile 2 (Patch 0.5.5) stash search regexes and Waystone revive schedules matching `regex_requirements.json` and `amazon_ice_shot.xml`, and write them to `regex_bundle.json`.

## Inputs
- `regex_requirements.json` — Requirements for CI/ES safe Waystone regex, juicing thresholds (`>=120%` Waystone Drop Chance OR `>=20%` Pack Size), and revive mod counts `[0, 2, 4, 6]`.
- `amazon_ice_shot.xml` — Build to evaluate for build-specific Waystone hazard detection.

## Requirements
1. **CI/ES Safe Waystone Regex (`es_ci_safe_regex`)**:
   - Must be `<=50` characters, use valid PoE2 stash negation syntax (`!"..."`, NOT `"!..."`), hide all CI/ES brick Waystone mods (`es_ci` archetype), and produce zero false positives on safe Waystones.
   - Also record `es_ci_brick_count` (number of brick hazards detected for `es_ci`).
2. **Juicing Waystone Regex (`juicing_regex`)**:
   - Must be `<=50` characters and match Waystone item text having `Waystone Drop Chance: +120%` or higher OR `Pack Size: +20%` or higher (while NOT matching `+119%` drop chance with `+19%` pack size).
3. **Build-Hydrated Safe Regex (`build_safe_regex`)**:
   - Compile the auto-hydrated safe runnable Waystone regex (`<=50` chars) for `amazon_ice_shot.xml` and list its detected `build_hazard_ids`.
4. **Revive Schedule (`revives_by_mod_count`)**:
   - Map `"0"`, `"2"`, `"4"`, `"6"` explicit Waystone modifiers to exact Patch `0.5.5` revive counts (integers).

## Deliverable: `regex_bundle.json`
```json
{
  "es_ci_safe_regex": "string",
  "es_ci_brick_count": 0,
  "juicing_regex": "string",
  "build_safe_regex": "string",
  "build_hazard_ids": ["..."],
  "revives_by_mod_count": {
    "0": 0,
    "2": 0,
    "4": 0,
    "6": 0
  }
}
```
