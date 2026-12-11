# PoE-Bench v1.1.0 — Model Benchmark Report (PoE2 Patch `latest`)

- **Generated:** `2026-12-11T06:13:24.566353+00:00`
- **Tasks:** `22` offline-deterministic execution tasks
- **Models Evaluated:** `1` (44 total trials; modes: `no-tools, with-poe2`)

## 1. Overall Model Leaderboard (`with-poe2`)

| Rank | Model | Family | Pass@1 | Cond. Pass (No-TO) | Wrong | Timeouts | Partial | Avg Turns | Avg Time | Total Tokens | Top Failure |
| ---: | :--- | :--- | :---: | :---: | ---: | ---: | :---: | ---: | ---: | ---: | :--- |
| 1 | `gpt-6.2-astra-max` | GPT | **20/22 (90.9%)** | 90.9% | 2 | 0 | 93.2% | 9.8 | 129.1s | 2,967,606 | `domain_logic_error` |

## 2. Model Family Comparison

| Family | Models | Best Model (Pass@1) | Mean Pass@1 | Mean Cond. Pass | Mean Partial | Mean Time/Task |
| :--- | ---: | :--- | :---: | :---: | :---: | ---: |
| **GPT** | 1 | `gpt-6.2-astra-max` (90.9%) | 90.9% | 90.9% | 93.2% | 129.1s |

## 3. Tool-Lift Ablation (`no-tools` vs. `with-poe2`)

| Model | Family | `no-tools` Pass@1 | `no-tools` Partial | `with-poe2` Pass@1 (Same Tasks) | Tool Lift |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `gpt-6.2-astra-max` | GPT | 0/22 (0.0%) | 9.1% | **20/22 (90.9%)** | **+90.9 pp** |

## 4. Task Discrimination & Pass Rate

| Task ID | Pillar | Diff | Trials Passed | Pass Rate | Mean Partial | Common Failure |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `01-pob-dewater-audit` | Headless PoB2 | `medium` | 1/1 | 100.0% | 100.0% | `none` |
| `02-pob-sixlink-swap-export` | Headless PoB2 | `medium` | 1/1 | 100.0% | 100.0% | `none` |
| `03-pob-hc-survival-respec` | Headless PoB2 | `medium` | 1/1 | 100.0% | 100.0% | `none` |
| `04-budget-upgrade-frontier` | Trade & Upgrades | `hard` | 1/1 | 100.0% | 100.0% | `none` |
| `05-craft-midbench-rescue` | Crafting | `hard` | 0/1 | 0.0% | 50.0% | `domain_logic_error` |
| `06-craft-buy-vs-craft-policy` | Crafting | `medium` | 1/1 | 100.0% | 100.0% | `none` |
| `07-waystone-regex-compiler` | Atlas & Regex | `medium` | 1/1 | 100.0% | 100.0% | `none` |
| `08-quadtab-dump-triage` | Trade & Upgrades | `medium` | 1/1 | 100.0% | 100.0% | `none` |
| `09-filter-doctor-heal` | Loot Filters | `easy` | 1/1 | 100.0% | 100.0% | `none` |
| `10-filter-coop-cvd-studio` | Loot Filters | `hard` | 1/1 | 100.0% | 100.0% | `none` |
| `11-cn-bilingual-normalization` | Roster & Localization | `medium` | 1/1 | 100.0% | 100.0% | `none` |
| `12-day0-blind-theorycraft` | Day-0 Theorycraft | `hard` | 0/1 | 0.0% | 0.0% | `domain_logic_error` |
| `13-pob-open-build-repair` | Headless PoB2 | `hard` | 1/1 | 100.0% | 100.0% | `none` |
| `14-pob-progression-gold-diff` | Headless PoB2 | `hard` | 1/1 | 100.0% | 100.0% | `none` |
| `15-pob-whatif-borrowed-attribution` | Headless PoB2 | `hard` | 1/1 | 100.0% | 100.0% | `none` |
| `16-pob-radius-jewel-tree-pathing` | Headless PoB2 | `hard` | 1/1 | 100.0% | 100.0% | `none` |
| `17-craft-bankroll-tailrisk-decision` | Crafting | `hard` | 1/1 | 100.0% | 100.0% | `none` |
| `18-atlas-coop-waystone-tablet-audit` | Atlas & Regex | `hard` | 1/1 | 100.0% | 100.0% | `none` |
| `19-adversarial-pob-contradictions` | Headless PoB2 | `hard` | 1/1 | 100.0% | 100.0% | `none` |
| `20-cn-filter-build-e2e-synthesis` | Multi-Pillar Synthesis | `hard` | 1/1 | 100.0% | 100.0% | `none` |
| `21-pob-multi-slot-pareto-optimizer` | Trade & Upgrades | `hard` | 1/1 | 100.0% | 100.0% | `none` |
| `22-pob-dual-build-forensic-parity` | Headless PoB2 | `hard` | 1/1 | 100.0% | 100.0% | `none` |

## 5. Task × Model Matrix

| Model | `01` | `02` | `03` | `04` | `05` | `06` | `07` | `08` | `09` | `10` | `11` | `12` | `13` | `14` | `15` | `16` | `17` | `18` | `19` | `20` | `21` | `22` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `gpt-6.2-astra-max` | PASS | PASS | PASS | PASS | 1/2 | PASS | PASS | PASS | PASS | PASS | PASS | 0/3 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |

## 6. Stuck-Mode & Failure Taxonomy

| Failure Mode | Count | Share of Failures |
| :--- | ---: | ---: |
| `domain_logic_error` | 2 | 100.0% |
