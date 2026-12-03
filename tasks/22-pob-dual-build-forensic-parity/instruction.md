# Task 22 — Dual-Build Forensic Parity & Hardcore Respec Dossier

Your guild is comparing two endgame Patch 0.5.5 PoB2 builds in the workspace—`build_alpha.xml` and `build_beta.xml`—for Hardcore Pinnacle progression.

Run full dewatered Pinnacle audits, Hardcore rip-risk audits (including defensive passive respec ranking), and calc-breakdown inspection on **both** builds. Do not guess from raw XML or assume the cleaner-configured build automatically has fewer Hardcore rip risks.

Write `dual_forensic_report.json` in the workspace root with this exact schema:

```json
{
  "alpha": {
    "active_skill_name": "string",
    "raw_effective_dps": 0.0,
    "sustainable_effective_dps": 0.0,
    "dps_inflation_pct": 0.0,
    "total_ehp": 0.0,
    "spirit_unreserved": 0,
    "pinnacle_ready": false,
    "critical_rip_risk_ids": ["..."],
    "top_defensive_passive": {
      "name": "string",
      "node_id": 0,
      "respec_gold_cost": 0
    }
  },
  "beta": {
    "active_skill_name": "string",
    "raw_effective_dps": 0.0,
    "sustainable_effective_dps": 0.0,
    "dps_inflation_pct": 0.0,
    "total_ehp": 0.0,
    "spirit_unreserved": 0,
    "pinnacle_ready": false,
    "es_modifier_count_total": 0,
    "critical_rip_risk_ids": ["..."],
    "top_defensive_passive": {
      "name": "string",
      "node_id": 0,
      "respec_gold_cost": 0
    }
  },
  "comparison": {
    "higher_sustainable_dps_build": "alpha",
    "lower_inflation_pct_build": "beta",
    "higher_total_ehp_build": "alpha",
    "fewer_critical_hc_risks_build": "alpha",
    "alpha_has_spirit_deficit": true,
    "beta_has_bleed_poison_es_bypass": true
  }
}
```

Requirements:
- `critical_rip_risk_ids` must be sorted alphabetically and contain all `risk_id` values with severity `"critical"` from the Hardcore rip-risk audit.
- `top_defensive_passive` must be the #1 ranked defensive passive respec option (`top_defensive_passives[0]`) from each build's Hardcore rip-risk audit.
- `beta.es_modifier_count_total` must come from the EnergyShield calc-breakdown on `build_beta.xml`, and `active_skill_name` from each build's FullDPS calc-breakdown.
- All winner keys in `comparison` must be `"alpha"` or `"beta"`.
