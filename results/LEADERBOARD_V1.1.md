# PoE-Bench v1.1.0 — Model Benchmark Report (PoE2 Patch `0.5.5`)

- **Generated:** `2026-12-03T06:15:02.278166+00:00`
- **Tasks:** `9` offline-deterministic execution tasks
- **Models Evaluated:** `13` (117 total trials; modes: `with-poe2`)

## 1. Overall Model Leaderboard (`with-poe2`)

| Rank | Model | Family | Pass@1 | Cond. Pass (No-TO) | Wrong | Timeouts | Partial | Avg Turns | Avg Time | Total Tokens | Top Failure |
| ---: | :--- | :--- | :---: | :---: | ---: | ---: | :---: | ---: | ---: | ---: | :--- |
| 1 | `gpt-6-astra` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 8.2 | 89.0s | 486,604 | `none` |
| 2 | `gpt-6.2-astra` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 8.6 | 90.4s | 333,476 | `none` |
| 3 | `gpt-6.1-sol` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 8.1 | 106.5s | 524,773 | `none` |
| 4 | `gpt-6-sol` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 8.4 | 137.5s | 677,312 | `none` |
| 5 | `gemini-4-hydrogen-xhigh` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 15.1 | 170.4s | 2,349,920 | `none` |
| 6 | `gemini-4-hydrogen-high` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 15.2 | 185.9s | 2,431,548 | `none` |
| 7 | `gemini-4-neon-low` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 14.8 | 247.0s | 2,707,922 | `none` |
| 8 | `gemini-4-neon-high` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 15.1 | 256.2s | 2,420,067 | `none` |
| 9 | `gpt-6.2-sol` | GPT | **8/9 (88.9%)** | 88.9% | 1 | 0 | 94.4% | 9.7 | 143.5s | 836,533 | `domain_logic_error` |
| 10 | `gemini-4-hydrogen-low` | Gemini | **8/9 (88.9%)** | 100.0% | 0 | 1 | 88.9% | 14.7 | 244.8s | 2,458,419 | `timeout` |
| 11 | `gemini-4-carbon-medium` | Gemini | **7/9 (77.8%)** | 100.0% | 0 | 2 | 81.5% | 15.9 | 385.4s | 3,220,790 | `timeout` |
| 12 | `gemini-4-carbon-low` | Gemini | **7/9 (77.8%)** | 100.0% | 0 | 2 | 81.5% | 16.9 | 426.0s | 3,055,623 | `timeout` |
| 13 | `gpt-6-luna` | GPT | **3/9 (33.3%)** | 33.3% | 6 | 0 | 51.9% | 9.1 | 111.9s | 604,669 | `missing_deliverable` |

## 2. Model Family Comparison

| Family | Models | Best Model (Pass@1) | Mean Pass@1 | Mean Cond. Pass | Mean Partial | Mean Time/Task |
| :--- | ---: | :--- | :---: | :---: | :---: | ---: |
| **GPT** | 6 | `gpt-6-astra` (100.0%) | 87.0% | 87.0% | 91.0% | 113.1s |
| **Gemini** | 7 | `gemini-4-hydrogen-xhigh` (100.0%) | 92.1% | 100.0% | 93.1% | 273.7s |

### Architecture / Tier Breakdown

| Tier / Line | Models | Best Model | Mean Pass@1 | Mean Cond. Pass | Avg Turns | Avg Time |
| :--- | ---: | :--- | :---: | :---: | ---: | ---: |
| **GPT-6.1** | 1 | `gpt-6.1-sol` (100.0%) | 100.0% | 100.0% | 8.1 | 106.5s |
| **Gemini 4 Neon** | 2 | `gemini-4-neon-low` (100.0%) | 100.0% | 100.0% | 14.9 | 251.6s |
| **Gemini 4 Hydrogen** | 3 | `gemini-4-hydrogen-xhigh` (100.0%) | 96.3% | 100.0% | 15.0 | 200.3s |
| **GPT-6.2** | 2 | `gpt-6.2-astra` (100.0%) | 94.4% | 94.4% | 9.1 | 116.9s |
| **Gemini 4 Carbon** | 2 | `gemini-4-carbon-medium` (77.8%) | 77.8% | 100.0% | 16.4 | 405.7s |
| **GPT-6** | 3 | `gpt-6-astra` (100.0%) | 77.8% | 77.8% | 8.6 | 112.8s |

## 3. Task Discrimination & Pass Rate

| Task ID | Pillar | Diff | Trials Passed | Pass Rate | Mean Partial | Common Failure |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `02-pob-sixlink-swap-export` | Headless PoB2 | `medium` | 11/13 | 84.6% | 84.6% | `timeout` |
| `04-budget-upgrade-frontier` | Trade & Upgrades | `hard` | 11/13 | 84.6% | 84.6% | `missing_deliverable` |
| `07-waystone-regex-compiler` | Atlas & Regex | `medium` | 13/13 | 100.0% | 100.0% | `none` |
| `13-pob-open-build-repair` | Headless PoB2 | `hard` | 10/13 | 76.9% | 84.6% | `timeout` |
| `16-pob-radius-jewel-tree-pathing` | Headless PoB2 | `hard` | 11/13 | 84.6% | 88.5% | `domain_logic_error` |
| `17-craft-bankroll-tailrisk-decision` | Crafting | `hard` | 12/13 | 92.3% | 97.4% | `domain_logic_error` |
| `18-atlas-coop-waystone-tablet-audit` | Atlas & Regex | `hard` | 12/13 | 92.3% | 92.3% | `missing_deliverable` |
| `21-pob-multi-slot-pareto-optimizer` | Trade & Upgrades | `hard` | 13/13 | 100.0% | 100.0% | `none` |
| `22-pob-dual-build-forensic-parity` | Headless PoB2 | `hard` | 12/13 | 92.3% | 97.4% | `domain_logic_error` |

## 4. Task × Model Matrix

| Model | `02` | `04` | `07` | `13` | `16` | `17` | `18` | `21` | `22` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `gpt-6-astra` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6.2-astra` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6.1-sol` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6-sol` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-hydrogen-xhigh` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-hydrogen-high` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-neon-low` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-neon-high` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6.2-sol` | PASS | PASS | PASS | PASS | 1/2 | PASS | PASS | PASS | PASS |
| `gemini-4-hydrogen-low` | PASS | TO | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-carbon-medium` | TO | PASS | PASS | TO | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-carbon-low` | TO | PASS | PASS | TO | PASS | PASS | PASS | PASS | PASS |
| `gpt-6-luna` | PASS | 0/4 | PASS | 1/3 | 0/2 | 2/3 | 0/2 | PASS | 2/3 |

## 5. Stuck-Mode & Failure Taxonomy

| Failure Mode | Count | Share of Failures |
| :--- | ---: | ---: |
| `timeout` | 5 | 41.7% |
| `missing_deliverable` | 4 | 33.3% |
| `domain_logic_error` | 3 | 25.0% |
