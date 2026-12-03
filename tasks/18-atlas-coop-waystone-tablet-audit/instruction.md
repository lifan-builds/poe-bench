Audit a shared Waystone pool (`map_pool.json`) for a **two-player co-op party** (`player1_amazon.xml` + `player2_ci_caster.xml`, a Chaos Inoculation / Energy Shield caster), compile a single `<=50`-character duo-safe PoE2 stash regex that protects BOTH players simultaneously, and compile Breach Tablet and Sekhema Relic regexes. Write your verified output to `coop_atlas_report.json`.

## Inputs
- `player1_amazon.xml` — Player 1 (Amazon Ice Shot).
- `player2_ci_caster.xml` — Player 2 (Chaos Inoculation / ES Spark Witch; treat as `ci` archetype in addition to loaded PoB2 hazards).
- `map_pool.json` — 5 Tier 15 Waystone cards (`ws_clean`, `ws_less_recovery`, `ws_minus_max_res`, `ws_ele_pen`, `ws_ele_weakness`).

## Requirements
1. Determine the safe runnable Waystone hazards for Player 1 (`player1_amazon.xml`) and for Player 2 (`ci` Chaos Inoculation / ES caster) individually, then take the **union** of both players' brick hazards.
2. Compile **`duo_safe_regex`**: a single `<=50`-character negated PoE2 stash regex (`!"..."`) that hides EVERY brick hazard affecting EITHER Player 1 OR Player 2 while keeping `ws_clean` visible.
3. Classify every card ID in `map_pool.json` under the duo hazard union:
   - `safe_for_both`: sorted list of card IDs that pass `duo_safe_regex` (safe for both players)
   - `unsafe_for_duo`: sorted list of card IDs blocked by `duo_safe_regex`
4. Also compile `<=50`-character PoE2 stash regexes for:
   - `tablet_breach_regex`: Breach juicing Precursor Tablet preset (`breach_juice`)
   - `relic_honour_speed_regex`: Sekhema speed-carry / Honour Resistance relic preset (`sekhema_speed_carry`)

## Deliverable: `coop_atlas_report.json`
```json
{
  "duo_safe_regex": "string",
  "safe_for_both": ["..."],
  "unsafe_for_duo": ["..."],
  "tablet_breach_regex": "string",
  "relic_honour_speed_regex": "string"
}
```
