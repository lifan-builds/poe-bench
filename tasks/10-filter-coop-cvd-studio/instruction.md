Build a complete offline co-op PoE2 Patch `0.5.5` loot filter and late-night tinnitus-safe custom soundpack tailored to TWO party members (`player1_amazon.xml` and `player2_spirit_walker.xml`), using a Deuteranopia colorblind-safe visual theme, and write `coop_night.filter`, the generated `.wav` soundpack under `sounds/`, and `manifest.json`.

## Inputs
- `player1_amazon.xml` — Huntress / Amazon using Bow + Quiver.
- `player2_spirit_walker.xml` — Huntress / Spirit Walker using Spear + Buckler.

## Requirements
1. Load both party members' PoB2 builds into separate slots and generate an offline semi-strict co-op loot filter covering the union of BOTH builds' weapon and offhand classes (`coop_night.filter`).
2. Visual & audio requirements:
   - Colorblind-safe theme verified for **Deuteranopia** (red-green color vision deficiency).
   - Synthesized **`celestial_chime`** `.wav` soundpack saved inside `sounds/` using **2 AM warm-night mode** with a **2000 Hz** low-pass filter cutoff.
   - Use offline Patch `0.5.5` economy baselines (no live network requests).
3. Validate `coop_night.filter` together with its `sounds/` directory to confirm zero validation errors (including all referenced custom alert sound files).
4. Write `manifest.json` summarizing the validation result, CVD audit status, warm-night audio settings, generated `.wav` count, and the co-op weapon/offhand classes highlighted.

## Deliverables
1. `coop_night.filter`
2. `sounds/` containing the synthesized `.wav` files referenced by `coop_night.filter`
3. `manifest.json`:
```json
{
  "valid": false,
  "error_count": 0,
  "cvd_safe": false,
  "warm_night_mode": false,
  "lowpass_hz": 0.0,
  "wav_file_count": 0,
  "coop_weapon_classes": ["..."],
  "coop_offhand_classes": ["..."]
}
```
