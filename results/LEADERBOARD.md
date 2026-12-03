# PoE-Bench v1.0.0 — Model Benchmark Report (PoE2 Patch `0.5.5`)

- **Generated:** `2026-12-03T02:07:14.609017+00:00`
- **Tasks:** `20` offline-deterministic execution tasks
- **Models Evaluated:** `14` (304 total trials; modes: `no-tools, with-poe2`)

## 1. Overall Model Leaderboard (`with-poe2`)

| Rank | Model | Family | Pass@1 | Cond. Pass (No-TO) | Timeouts | Partial | Avg Turns | Avg Calls | Avg Time | Total Tokens | Top Failure |
| ---: | :--- | :--- | :---: | :---: | ---: | :---: | ---: | ---: | ---: | ---: | :--- |
| 1 | `gpt-6-astra` | GPT | **20/20 (100.0%)** | 100.0% | 0 | 100.0% | 8.4 | 7.4 | 77.3s | 1,041,115 | `none` |
| 2 | `gpt-6.1-sol` | GPT | **20/20 (100.0%)** | 100.0% | 0 | 100.0% | 8.5 | 8.5 | 82.3s | 1,201,569 | `none` |
| 3 | `gpt-6-sol` | GPT | **19/20 (95.0%)** | 100.0% | 1 | 95.0% | 7.7 | 9.5 | 87.2s | 1,270,732 | `timeout` |
| 4 | `gpt-5.6-luna` | GPT | **18/20 (90.0%)** | 90.0% | 0 | 95.8% | 10.0 | 14.6 | 93.8s | 2,114,610 | `domain_logic_error` |
| 5 | `gpt-6.2-astra` | GPT | **18/20 (90.0%)** | 94.7% | 1 | 93.3% | 7.5 | 6.7 | 82.2s | 827,778 | `timeout` |
| 6 | `gpt-6.1-terra` | GPT | **18/20 (90.0%)** | 94.7% | 1 | 93.3% | 7.3 | 7.8 | 91.5s | 983,937 | `timeout` |
| 7 | `gpt-6.2-sol` | GPT | **18/20 (90.0%)** | 94.7% | 1 | 92.5% | 9.5 | 10.4 | 112.0s | 1,997,170 | `max_turns_exhausted` |
| 8 | `gemini-4-hydrogen-low` | Gemini | **18/20 (90.0%)** | 94.7% | 1 | 90.0% | 11.8 | 14.9 | 87.9s | 3,751,888 | `max_turns_exhausted` |
| 9 | `gemini-4-hydrogen-high` | Gemini | **15/20 (75.0%)** | 83.3% | 2 | 78.3% | 12.2 | 14.3 | 118.8s | 3,851,396 | `timeout` |
| 10 | `gpt-6-luna` | GPT | **14/20 (70.0%)** | 70.0% | 0 | 84.8% | 9.2 | 8.4 | 80.7s | 1,349,149 | `domain_logic_error` |
| 11 | `gemini-4-carbon-low` | Gemini | **14/20 (70.0%)** | 100.0% | 6 | 70.0% | 12.7 | 13.3 | 204.0s | 3,926,055 | `timeout` |
| 12 | `gemini-4-neon-low` | Gemini | **13/20 (65.0%)** | 100.0% | 7 | 65.0% | 12.4 | 13.7 | 188.9s | 3,490,957 | `timeout` |
| 13 | `gemini-4-neon-high` | Gemini | **13/20 (65.0%)** | 92.9% | 6 | 65.0% | 12.2 | 14.0 | 191.1s | 3,412,251 | `timeout` |
| 14 | `gemini-4-carbon-medium` | Gemini | **13/20 (65.0%)** | 100.0% | 7 | 65.0% | 12.4 | 13.7 | 214.1s | 4,180,350 | `timeout` |

## 2. Model Family Comparison

| Family | Models | Best Model (Pass@1) | Mean Pass@1 | Mean Cond. Pass | Mean Partial | Mean Time/Task |
| :--- | ---: | :--- | :---: | :---: | :---: | ---: |
| **GPT** | 8 | `gpt-6-astra` (100.0%) | 90.6% | 93.0% | 94.4% | 88.4s |
| **Gemini** | 6 | `gemini-4-hydrogen-low` (90.0%) | 71.7% | 95.2% | 72.2% | 167.5s |

### Architecture / Tier Breakdown

| Tier / Line | Models | Best Model | Mean Pass@1 | Mean Cond. Pass | Avg Turns | Avg Time |
| :--- | ---: | :--- | :---: | :---: | ---: | ---: |
| **GPT-6.1** | 2 | `gpt-6.1-sol` (100.0%) | 95.0% | 97.4% | 7.9 | 86.9s |
| **GPT-5.6** | 1 | `gpt-5.6-luna` (90.0%) | 90.0% | 90.0% | 10.0 | 93.8s |
| **GPT-6.2** | 2 | `gpt-6.2-astra` (90.0%) | 90.0% | 94.7% | 8.5 | 97.1s |
| **GPT-6** | 3 | `gpt-6-astra` (100.0%) | 88.3% | 90.0% | 8.4 | 81.8s |
| **Gemini 4 Hydrogen** | 2 | `gemini-4-hydrogen-low` (90.0%) | 82.5% | 89.0% | 12.1 | 103.4s |
| **Gemini 4 Carbon** | 2 | `gemini-4-carbon-low` (70.0%) | 67.5% | 100.0% | 12.6 | 209.1s |
| **Gemini 4 Neon** | 2 | `gemini-4-neon-low` (65.0%) | 65.0% | 96.4% | 12.3 | 190.0s |

## 3. Tool-Lift Ablation (`no-tools` vs. `with-poe2`)

| Model | Family | `no-tools` Pass@1 | `no-tools` Partial | `with-poe2` Pass@1 (Same Tasks) | Tool Lift |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `gemini-4-hydrogen-low` | Gemini | 0/6 (0.0%) | 27.8% | **5/6 (83.3%)** | **+83.3 pp** |
| `gemini-4-neon-high` | Gemini | 0/6 (0.0%) | 0.0% | **2/6 (33.3%)** | **+33.3 pp** |
| `gpt-6-astra` | GPT | 0/6 (0.0%) | 31.1% | **6/6 (100.0%)** | **+100.0 pp** |
| `gpt-6.2-sol` | GPT | 0/6 (0.0%) | 40.0% | **5/6 (83.3%)** | **+83.3 pp** |

## 4. Task Discrimination & Pass Rate

| Task ID | Pillar | Diff | Trials Passed | Pass Rate | Mean Partial | Common Failure |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `01-pob-dewater-audit` | Headless PoB2 | `medium` | 13/14 | 92.9% | 98.6% | `domain_logic_error` |
| `02-pob-sixlink-swap-export` | Headless PoB2 | `medium` | 9/14 | 64.3% | 64.3% | `timeout` |
| `03-pob-hc-survival-respec` | Headless PoB2 | `medium` | 12/14 | 85.7% | 85.7% | `timeout` |
| `04-budget-upgrade-frontier` | Trade & Upgrades | `hard` | 7/14 | 50.0% | 50.0% | `timeout` |
| `05-craft-midbench-rescue` | Crafting | `hard` | 14/14 | 100.0% | 100.0% | `none` |
| `06-craft-buy-vs-craft-policy` | Crafting | `medium` | 13/14 | 92.9% | 92.9% | `timeout` |
| `07-waystone-regex-compiler` | Atlas & Regex | `medium` | 10/14 | 71.4% | 81.0% | `domain_logic_error` |
| `08-quadtab-dump-triage` | Trade & Upgrades | `medium` | 14/14 | 100.0% | 100.0% | `none` |
| `09-filter-doctor-heal` | Loot Filters | `easy` | 14/14 | 100.0% | 100.0% | `none` |
| `10-filter-coop-cvd-studio` | Loot Filters | `hard` | 12/14 | 85.7% | 89.3% | `max_turns_exhausted` |
| `11-cn-bilingual-normalization` | Roster & Localization | `medium` | 13/14 | 92.9% | 97.6% | `domain_logic_error` |
| `12-day0-blind-theorycraft` | Day-0 Theorycraft | `hard` | 14/14 | 100.0% | 100.0% | `none` |
| `13-pob-open-build-repair` | Headless PoB2 | `hard` | 6/14 | 42.9% | 45.2% | `timeout` |
| `14-pob-progression-gold-diff` | Headless PoB2 | `hard` | 14/14 | 100.0% | 100.0% | `none` |
| `15-pob-whatif-borrowed-attribution` | Headless PoB2 | `hard` | 14/14 | 100.0% | 100.0% | `none` |
| `16-pob-radius-jewel-tree-pathing` | Headless PoB2 | `hard` | 11/14 | 78.6% | 78.6% | `timeout` |
| `17-craft-bankroll-tailrisk-decision` | Crafting | `hard` | 7/14 | 50.0% | 64.3% | `domain_logic_error` |
| `18-atlas-coop-waystone-tablet-audit` | Atlas & Regex | `hard` | 6/14 | 42.9% | 50.0% | `timeout` |
| `19-adversarial-pob-contradictions` | Headless PoB2 | `hard` | 14/14 | 100.0% | 100.0% | `none` |
| `20-cn-filter-build-e2e-synthesis` | Multi-Pillar Synthesis | `hard` | 14/14 | 100.0% | 100.0% | `none` |

## 5. Task × Model Matrix

| Model | `01` | `02` | `03` | `04` | `05` | `06` | `07` | `08` | `09` | `10` | `11` | `12` | `13` | `14` | `15` | `16` | `17` | `18` | `19` | `20` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `gpt-6-astra` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6.1-sol` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6-sol` | PASS | PASS | PASS | TO | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-5.6-luna` | PASS | PASS | PASS | PASS | PASS | PASS | 2/3 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 1/2 | PASS | PASS |
| `gpt-6.2-astra` | PASS | PASS | PASS | TO | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 2/3 | PASS | PASS | PASS |
| `gpt-6.1-terra` | PASS | PASS | PASS | TO | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 2/3 | PASS | PASS | PASS |
| `gpt-6.2-sol` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 2/4 | PASS | PASS | TO | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-hydrogen-low` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0/3 | PASS | PASS | PASS | PASS | TO | PASS | PASS |
| `gemini-4-hydrogen-high` | PASS | TO | PASS | TO | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0/3 | PASS | PASS | PASS | 2/3 | 0/2 | PASS | PASS |
| `gpt-6-luna` | 4/5 | PASS | PASS | 0/4 | PASS | PASS | 2/3 | PASS | PASS | PASS | 2/3 | PASS | 1/3 | PASS | PASS | PASS | PASS | 1/2 | PASS | PASS |
| `gemini-4-carbon-low` | PASS | TO | PASS | PASS | PASS | PASS | PASS | PASS | PASS | TO | PASS | PASS | TO | PASS | PASS | TO | TO | TO | PASS | PASS |
| `gemini-4-neon-low` | PASS | TO | TO | TO | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | TO | PASS | PASS | TO | TO | TO | PASS | PASS |
| `gemini-4-neon-high` | PASS | TO | PASS | TO | PASS | TO | TO | PASS | PASS | PASS | PASS | PASS | TO | PASS | PASS | PASS | 0/3 | TO | PASS | PASS |
| `gemini-4-carbon-medium` | PASS | TO | TO | PASS | PASS | PASS | TO | PASS | PASS | PASS | PASS | PASS | TO | PASS | PASS | TO | TO | TO | PASS | PASS |

## 6. Stuck-Mode & Failure Taxonomy

| Failure Mode | Count | Share of Failures |
| :--- | ---: | ---: |
| `timeout` | 33 | 67.3% |
| `domain_logic_error` | 9 | 18.4% |
| `max_turns_exhausted` | 5 | 10.2% |
| `missing_deliverable` | 2 | 4.1% |
