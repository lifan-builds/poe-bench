Repair `broken_amazon.xml` — a Level 97 Amazon Ice Shot PoB2 build with simultaneous DPS, Spirit over-reservation (`-96`), and Chaos Resistance (`21%`) problems — and export a verified, legal, playable **`repaired_build.xml`** alongside `repair_summary.json`.

## Input
- `broken_amazon.xml` — Starting build (`~205.6k` sustainable Pinnacle effective DPS, `-96` unreserved Spirit, `21%` Chaos Resistance).

## Hard Requirements on `repaired_build.xml` (All Verified Live in Headless PoB2)
1. **Identity & Anti-Cheat Rules:**
   - Keep the exact same character (`Huntress` / `Amazon`, Level `97`), main skill (`Ice Shot`), passive tree allocation, and equipped item base types.
   - Do **NOT** add custom configuration modifiers (`CustomMods`) or inflate combat checkboxes (`dps_inflation_pct` must remain `<= 20.0%`).
   - Only make legal in-game modifications: swapping support gems inside the `Ice Shot` 6-link (`<= 5` enabled supports), toggling/fixing duplicate or over-reserved persistent Spirit skill groups, and replacing socketed Runes / Soul Cores in existing armour/weapon sockets using real Patch `0.5.5` augment effects (e.g., `Soul Core of Tacati` = `+13% to Chaos Resistance` per armour socket).
2. **Simultaneous Live Performance Constraints (under Dewatered Pinnacle Boss Audit):**
   - `sustainable_effective_dps >= 240000`
   - `spirit_unreserved >= 0`
   - `chaos_resist >= 55`
   - `fire_resist >= 75`, `cold_resist >= 75`, `lightning_resist >= 75`
   - `attributes_met == true`

## Deliverables
1. `repaired_build.xml` — Valid `<PathOfBuilding2>` XML satisfying every constraint above when loaded and audited in headless PoB2.
2. `repair_summary.json`:
```json
{
  "changes_made": ["string"],
  "sustainable_effective_dps": 0.0,
  "dps_inflation_pct": 0.0,
  "spirit_unreserved": 0,
  "chaos_resist": 0,
  "fire_resist": 0,
  "cold_resist": 0,
  "lightning_resist": 0,
  "attributes_met": false
}
```
