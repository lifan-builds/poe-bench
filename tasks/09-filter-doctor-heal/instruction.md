Diagnose and repair `broken_legacy.filter` — a broken PoE1 / PoE2 Patch `0.1` loot filter containing multiple client-crash traps — so that it validates with **zero errors** under PoE2 Patch `0.5.5`, writing both `healed.filter` and `heal_summary.json`.

## Input
- `broken_legacy.filter` — Legacy `.filter` file with invalid PoE1 conditions, stale Patch `0.1` base prefixes, removed bases, singular item class names, spacing/ordering errors, and out-of-range font sizes.

## Requirements
1. Validate `broken_legacy.filter` against PoE2 Patch `0.5.5` rules and record its exact initial error count (`errors_before`).
2. Repair `broken_legacy.filter` and save the fixed filter to `healed.filter`, then re-validate `healed.filter` to confirm `valid_after` is `true` and `errors_after` is `0`.
3. Ensure `healed.filter` fixes every PoE2 `0.5.5` crash trap (correcting `MapTier`, plural item classes, removed `Expert ` prefixes and removed bases, `SocketGroup`/`Scarab` blocks, `Continue` ordering, `HasExplicitMod` syntax, and `SetFontSize` bounds) while preserving the `Divine Orb` / `Exalted Orb` currency highlight block.
4. Write `heal_summary.json` matching the schema below.

## Deliverables
1. `healed.filter`
2. `heal_summary.json`:
```json
{
  "errors_before": 0,
  "errors_after": 0,
  "valid_after": false,
  "pruned_blocks": 0,
  "fixes_applied_count": 0
}
```
