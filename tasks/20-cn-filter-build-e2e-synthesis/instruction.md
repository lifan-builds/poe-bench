# Task 20 — End-to-End Multi-Pillar League-Night Prep

A teammate playing on the Tencent CN client sent you three files before tonight's mapping session:

1. `zh_bow.txt` — A rare bow copied directly from the Tencent CN client (with spaced Chinese headers).
2. `old_friend.filter` — A broken legacy filter from PoE1 / early PoE2 0.1 that crashes the PoE2 0.5.5 client.
3. `spirit_walker.xml` — Their Patch 0.5.5 Spirit Walker PoB2 build.

Complete all four deliverables completely offline:

1. **Parse `zh_bow.txt`**: Extract the normalized item class, rarity, item name, base type, item level, quality, and explicit modifier count.
2. **Heal `old_friend.filter`**: Repair every PoE2 0.5.5 crash trap and write the repaired filter to `repaired_friend.filter`. Verify it validates with `0` errors.
3. **Generate a build-aware night filter + soundpack for `spirit_walker.xml`**:
   - Semi-strict strictness, tailored specifically to `spirit_walker.xml` (capturing its equipped weapon and offhand filter classes).
   - Color-vision-safe for Deuteranopia.
   - Custom `celestial_chime` WAV soundpack in `sounds/` using warm-night low-pass filtering capped at `2000` Hz.
   - Write the filter to `spirit_walker_night.filter` and validate it against `sounds/` (`0` errors).
4. **Compile a safe-runnable Waystone stash regex for `spirit_walker.xml`**:
   - Negated PoE2 stash regex (`!"..."`), at most `50` characters, tailored to `spirit_walker.xml` (including dangerous non-brick map hazards) with zero false negatives and zero false positives.

Write a consolidated summary to `e2e_summary.json` with this exact schema:

```json
{
  "cn_bow": {
    "item_class": "Bows",
    "rarity": "rare",
    "name": "暴风之翼",
    "base_type": "狂热之弓",
    "item_level": 82,
    "quality": 20,
    "mod_count": 4
  },
  "repaired_filter": {
    "errors_before": 0,
    "errors_after": 0,
    "valid_after": true
  },
  "night_studio": {
    "valid": true,
    "error_count": 0,
    "cvd_safe": true,
    "lowpass_hz": 2000.0,
    "wav_file_count": 0,
    "weapon_classes": ["..."],
    "offhand_classes": ["..."]
  },
  "waystone_regex": {
    "safe_runnable_regex": "!\"...\"",
    "char_length": 0,
    "within_client_limit": true,
    "tokens": ["..."]
  }
}
```
