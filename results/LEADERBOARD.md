# PoE-Bench v0.1.0 — Model Benchmark Report (PoE2 Patch `0.5.5`)

- **Generated:** `2026-12-02T22:51:55.012868+00:00`
- **Tasks:** `12` offline-deterministic execution tasks
- **Models Evaluated:** `14` (168 total trials)

## 1. Overall Model Leaderboard

| Rank | Model | Family | Pass@1 | Partial Score | Avg Turns | Avg Calls | Avg Time | Total Tokens | Top Failure Mode |
| ---: | :--- | :--- | :---: | :---: | ---: | ---: | ---: | ---: | :--- |
| 1 | `gemini-4-hydrogen-low` | Gemini | **12/12 (100.0%)** | 100.0% | 10.9 | 14.3 | 63.4s | 1,739,209 | `none` |
| 2 | `gpt-6-astra` | GPT | **12/12 (100.0%)** | 100.0% | 8.2 | 7.2 | 87.3s | 585,147 | `none` |
| 3 | `gpt-6.1-sol` | GPT | **12/12 (100.0%)** | 100.0% | 8.5 | 8.8 | 95.8s | 710,008 | `none` |
| 4 | `gpt-5.6-luna` | GPT | **11/12 (91.7%)** | 97.2% | 9.9 | 15.0 | 93.2s | 1,134,792 | `domain_logic_error` |
| 5 | `gpt-6.2-sol` | GPT | **11/12 (91.7%)** | 95.8% | 9.5 | 9.9 | 116.2s | 1,067,617 | `max_turns_exhausted` |
| 6 | `gpt-6.2-astra` | GPT | **11/12 (91.7%)** | 91.7% | 7.1 | 6.2 | 90.1s | 467,175 | `timeout` |
| 7 | `gpt-6-sol` | GPT | **11/12 (91.7%)** | 91.7% | 7.6 | 9.8 | 96.5s | 725,855 | `timeout` |
| 8 | `gpt-6.1-terra` | GPT | **11/12 (91.7%)** | 91.7% | 7.3 | 8.6 | 118.4s | 555,919 | `timeout` |
| 9 | `gemini-4-hydrogen-high` | Gemini | **10/12 (83.3%)** | 83.3% | 11.8 | 14.7 | 115.3s | 2,012,003 | `timeout` |
| 10 | `gemini-4-carbon-low` | Gemini | **10/12 (83.3%)** | 83.3% | 12.8 | 13.9 | 184.5s | 2,135,152 | `timeout` |
| 11 | `gemini-4-neon-low` | Gemini | **9/12 (75.0%)** | 75.0% | 12.3 | 13.9 | 177.3s | 1,889,024 | `timeout` |
| 12 | `gemini-4-carbon-medium` | Gemini | **9/12 (75.0%)** | 75.0% | 13.1 | 15.2 | 203.7s | 2,627,230 | `timeout` |
| 13 | `gpt-6-luna` | GPT | **8/12 (66.7%)** | 84.4% | 9.1 | 8.2 | 92.4s | 776,551 | `domain_logic_error` |
| 14 | `gemini-4-neon-high` | Gemini | **8/12 (66.7%)** | 66.7% | 11.5 | 13.8 | 190.2s | 1,714,242 | `timeout` |

## 2. Model Family Comparison

| Family | Models | Best Model (Pass@1) | Mean Pass@1 | Mean Partial Score | Mean Time/Task |
| :--- | ---: | :--- | :---: | :---: | ---: |
| **GPT** | 8 | `gpt-6-astra` (100.0%) | 90.6% | 94.1% | 98.7s |
| **Gemini** | 6 | `gemini-4-hydrogen-low` (100.0%) | 80.6% | 80.6% | 155.7s |

### Architecture / Tier Breakdown

| Tier / Line | Models | Best Model | Mean Pass@1 | Mean Partial | Avg Turns | Avg Time |
| :--- | ---: | :--- | :---: | :---: | ---: | ---: |
| **GPT-6.1** | 2 | `gpt-6.1-sol` (100.0%) | 95.8% | 95.8% | 7.9 | 107.1s |
| **Gemini 4 Hydrogen** | 2 | `gemini-4-hydrogen-low` (100.0%) | 91.7% | 91.7% | 11.4 | 89.3s |
| **GPT-5.6** | 1 | `gpt-5.6-luna` (91.7%) | 91.7% | 97.2% | 9.9 | 93.2s |
| **GPT-6.2** | 2 | `gpt-6.2-sol` (91.7%) | 91.7% | 93.8% | 8.3 | 103.1s |
| **GPT-6** | 3 | `gpt-6-astra` (100.0%) | 86.1% | 92.0% | 8.3 | 92.1s |
| **Gemini 4 Carbon** | 2 | `gemini-4-carbon-low` (83.3%) | 79.2% | 79.2% | 12.9 | 194.1s |
| **Gemini 4 Neon** | 2 | `gemini-4-neon-low` (75.0%) | 70.8% | 70.8% | 11.9 | 183.8s |

## 3. Task Discrimination & Pass Rate

| Task ID | Pillar | Diff | Models Passed | Pass Rate | Mean Partial | Common Failure |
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

## 4. Task × Model Matrix

| Model | `01` | `02` | `03` | `04` | `05` | `06` | `07` | `08` | `09` | `10` | `11` | `12` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `gemini-4-hydrogen-low` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6-astra` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6.1-sol` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-5.6-luna` | PASS | PASS | PASS | PASS | PASS | PASS | 2/3 | PASS | PASS | PASS | PASS | PASS |
| `gpt-6.2-sol` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 2/4 | PASS | PASS |
| `gpt-6.2-astra` | PASS | PASS | PASS | 0/4 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6-sol` | PASS | PASS | PASS | 0/4 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6.1-terra` | PASS | PASS | PASS | 0/4 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-hydrogen-high` | PASS | 0/3 | PASS | 0/4 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-carbon-low` | PASS | 0/3 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0/4 | PASS | PASS |
| `gemini-4-neon-low` | PASS | 0/3 | 0/3 | 0/4 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-carbon-medium` | PASS | 0/3 | 0/3 | PASS | PASS | PASS | 0/3 | PASS | PASS | PASS | PASS | PASS |
| `gpt-6-luna` | 4/5 | PASS | PASS | 0/4 | PASS | PASS | 2/3 | PASS | PASS | PASS | 2/3 | PASS |
| `gemini-4-neon-high` | PASS | 0/3 | PASS | 0/4 | PASS | 0/3 | 0/3 | PASS | PASS | PASS | PASS | PASS |

## 5. Stuck-Mode & Failure Taxonomy

| Failure Mode | Count | Share of Failures |
| :--- | ---: | ---: |
| `timeout` | 17 | 73.9% |
| `domain_logic_error` | 4 | 17.4% |
| `max_turns_exhausted` | 1 | 4.3% |
| `missing_deliverable` | 1 | 4.3% |
