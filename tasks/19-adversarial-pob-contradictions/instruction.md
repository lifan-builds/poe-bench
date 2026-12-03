# Task 19 — Adversarial PoB2 Forensic Triage (Three-Build Audit)

Your guild's build-review queue has three Path of Building 2 builds in the workspace that triggered contradictory debates:

1. `build_a_fake_rage.xml` — A Ranger claiming 30 Rage and recently-hit uptime in PoB config.
2. `build_b_real_rage.xml` — A Mercenary Spell Totem build claiming 30 Rage plus an active `Lavianga's Spirits` flask in `Flask 2`. Reviewers argued whether its config is padded or legitimate, and whether any non-config DPS caveats exist.
3. `build_c_lowlife_es.xml` — A Hardcore Witch stacking Energy Shield gear without Chaos Inoculation.

Run a full dewatered PoB2 audit on Builds A and B, and a Hardcore rip-risk audit on Build C, using the exact engine outputs rather than hand-waving heuristics.

Write your findings to `forensic_audit.json` in the workspace root with this exact schema:

```json
{
  "build_a_fake_rage": {
    "stripped_flags": ["..."],
    "rage_stripped": true,
    "buff_provenance_keys": [],
    "raw_effective_dps": 0.0,
    "sustainable_effective_dps": 0.0
  },
  "build_b_real_rage": {
    "stripped_flags": [],
    "rage_stripped": false,
    "flask_2_stripped": false,
    "rage_backing_sources": ["..."],
    "warning_codes": ["..."],
    "has_conditional_support_padding": true,
    "has_totem_per_totem_dps": true
  },
  "build_c_lowlife_es": {
    "has_chaos_inoculation": false,
    "bleed_poison_life_pool": 0.0,
    "chaos_es_effective_pool": 0.0,
    "critical_rip_risk_ids": ["..."],
    "has_bleed_poison_es_bypass": true,
    "has_chaos_2x_es_vulnerability": true
  }
}
```

Requirements:
- `stripped_flags` must contain the exact flag names stripped by the dewatered audit (empty list if none were stripped).
- `rage_backing_sources` for Build B must list the verified provenance strings backing `Rage` in the build.
- `warning_codes` for Build B must contain the exact warning codes reported by the audit.
- `critical_rip_risk_ids` for Build C must contain all `risk_id` values with severity `"critical"` from the Hardcore rip-risk audit.
- Report exact numeric engine outputs (`raw_effective_dps`, `sustainable_effective_dps`, `bleed_poison_life_pool`, `chaos_es_effective_pool`).
