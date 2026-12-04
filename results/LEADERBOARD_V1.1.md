# PoE-Bench v1.1.0 — Model Benchmark Report (PoE2 Patch `0.5.5`)

- **Generated:** `2026-12-04T01:56:47.355120+00:00`
- **Tasks:** `12` offline-deterministic execution tasks
- **Models Evaluated:** `18` (168 total trials; modes: `no-tools, with-poe2`)

## 1. Overall Model Leaderboard (`with-poe2`)

| Rank | Model | Family | Pass@1 | Cond. Pass (No-TO) | Wrong | Timeouts | Partial | Avg Turns | Avg Time | Total Tokens | Top Failure |
| ---: | :--- | :--- | :---: | :---: | ---: | ---: | :---: | ---: | ---: | ---: | :--- |
| 1 | `claude-sonnet-5-5-low` | Claude | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 9.7 | 86.4s | 1,657,620 | `none` |
| 2 | `gpt-6-astra` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 8.2 | 89.0s | 486,604 | `none` |
| 3 | `gpt-6.2-astra` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 8.6 | 90.4s | 333,476 | `none` |
| 4 | `claude-opus-5-5-low` | Claude | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 9.8 | 97.1s | 1,464,216 | `none` |
| 5 | `gpt-6.1-sol` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 8.1 | 106.5s | 524,773 | `none` |
| 6 | `claude-sonnet-5-5-high` | Claude | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 10.9 | 113.7s | 2,171,440 | `none` |
| 7 | `gpt-6-sol` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 8.4 | 137.5s | 677,312 | `none` |
| 8 | `gemini-4-hydrogen-xhigh` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 15.1 | 170.4s | 2,349,920 | `none` |
| 9 | `gemini-4-hydrogen-high` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 15.2 | 185.9s | 2,431,548 | `none` |
| 10 | `gemini-4-neon-xhigh` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 13.7 | 239.8s | 2,207,610 | `none` |
| 11 | `gemini-4-neon-low` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 14.8 | 247.0s | 2,707,922 | `none` |
| 12 | `gemini-4-neon-high` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 100.0% | 15.1 | 256.2s | 2,420,067 | `none` |
| 13 | `gpt-6.2-sol` | GPT | **8/9 (88.9%)** | 88.9% | 1 | 0 | 94.4% | 9.7 | 143.5s | 836,533 | `domain_logic_error` |
| 14 | `gemini-4-hydrogen-low` | Gemini | **8/9 (88.9%)** | 100.0% | 0 | 1 | 88.9% | 14.7 | 244.8s | 2,458,419 | `timeout` |
| 15 | `claude-opus-5-5-high` | Claude | **7/9 (77.8%)** | 77.8% | 2 | 0 | 83.3% | 10.0 | 138.0s | 1,589,045 | `domain_logic_error` |
| 16 | `gemini-4-carbon-medium` | Gemini | **7/9 (77.8%)** | 100.0% | 0 | 2 | 81.5% | 15.9 | 385.4s | 3,220,790 | `timeout` |
| 17 | `gemini-4-carbon-low` | Gemini | **7/9 (77.8%)** | 100.0% | 0 | 2 | 81.5% | 16.9 | 426.0s | 3,055,623 | `timeout` |
| 18 | `gpt-6-luna` | GPT | **3/9 (33.3%)** | 33.3% | 6 | 0 | 51.9% | 9.1 | 111.9s | 604,669 | `missing_deliverable` |

## 2. Model Family Comparison

| Family | Models | Best Model (Pass@1) | Mean Pass@1 | Mean Cond. Pass | Mean Partial | Mean Time/Task |
| :--- | ---: | :--- | :---: | :---: | :---: | ---: |
| **Claude** | 4 | `claude-sonnet-5-5-low` (100.0%) | 94.4% | 94.4% | 95.8% | 108.8s |
| **GPT** | 6 | `gpt-6-astra` (100.0%) | 87.0% | 87.0% | 91.0% | 113.1s |
| **Gemini** | 8 | `gemini-4-hydrogen-xhigh` (100.0%) | 93.1% | 100.0% | 94.0% | 269.4s |

### Architecture / Tier Breakdown

| Tier / Line | Models | Best Model | Mean Pass@1 | Mean Cond. Pass | Avg Turns | Avg Time |
| :--- | ---: | :--- | :---: | :---: | ---: | ---: |
| **Claude Sonnet** | 2 | `claude-sonnet-5-5-low` (100.0%) | 100.0% | 100.0% | 10.3 | 100.0s |
| **GPT-6.1** | 1 | `gpt-6.1-sol` (100.0%) | 100.0% | 100.0% | 8.1 | 106.5s |
| **Gemini 4 Neon** | 3 | `gemini-4-neon-xhigh` (100.0%) | 100.0% | 100.0% | 14.5 | 247.7s |
| **Gemini 4 Hydrogen** | 3 | `gemini-4-hydrogen-xhigh` (100.0%) | 96.3% | 100.0% | 15.0 | 200.3s |
| **GPT-6.2** | 2 | `gpt-6.2-astra` (100.0%) | 94.4% | 94.4% | 9.1 | 116.9s |
| **Claude Opus** | 2 | `claude-opus-5-5-low` (100.0%) | 88.9% | 88.9% | 9.9 | 117.5s |
| **Gemini 4 Carbon** | 2 | `gemini-4-carbon-medium` (77.8%) | 77.8% | 100.0% | 16.4 | 405.7s |
| **GPT-6** | 3 | `gpt-6-astra` (100.0%) | 77.8% | 77.8% | 8.6 | 112.8s |

## 3. Tool-Lift Ablation (`no-tools` vs. `with-poe2`)

| Model | Family | `no-tools` Pass@1 | `no-tools` Partial | `with-poe2` Pass@1 (Same Tasks) | Tool Lift |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `claude-sonnet-5-5-low` | Claude | 0/6 (0.0%) | 36.7% | **3/3 (100.0%)** | **+100.0 pp** |

## 4. Task Discrimination & Pass Rate

| Task ID | Pillar | Diff | Trials Passed | Pass Rate | Mean Partial | Common Failure |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `02-pob-sixlink-swap-export` | Headless PoB2 | `medium` | 16/18 | 88.9% | 88.9% | `timeout` |
| `04-budget-upgrade-frontier` | Trade & Upgrades | `hard` | 16/18 | 88.9% | 88.9% | `missing_deliverable` |
| `07-waystone-regex-compiler` | Atlas & Regex | `medium` | 18/18 | 100.0% | 100.0% | `none` |
| `13-pob-open-build-repair` | Headless PoB2 | `hard` | 15/18 | 83.3% | 88.9% | `timeout` |
| `16-pob-radius-jewel-tree-pathing` | Headless PoB2 | `hard` | 15/18 | 83.3% | 88.9% | `domain_logic_error` |
| `17-craft-bankroll-tailrisk-decision` | Crafting | `hard` | 17/18 | 94.4% | 98.1% | `domain_logic_error` |
| `18-atlas-coop-waystone-tablet-audit` | Atlas & Regex | `hard` | 17/18 | 94.4% | 94.4% | `missing_deliverable` |
| `21-pob-multi-slot-pareto-optimizer` | Trade & Upgrades | `hard` | 18/18 | 100.0% | 100.0% | `none` |
| `22-pob-dual-build-forensic-parity` | Headless PoB2 | `hard` | 16/18 | 88.9% | 92.6% | `domain_logic_error` |

## 5. Task × Model Matrix

| Model | `02` | `04` | `07` | `13` | `16` | `17` | `18` | `21` | `22` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `claude-sonnet-5-5-low` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6-astra` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6.2-astra` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `claude-opus-5-5-low` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6.1-sol` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `claude-sonnet-5-5-high` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6-sol` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-hydrogen-xhigh` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-hydrogen-high` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-neon-xhigh` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-neon-low` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-neon-high` | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `gpt-6.2-sol` | PASS | PASS | PASS | PASS | 1/2 | PASS | PASS | PASS | PASS |
| `gemini-4-hydrogen-low` | PASS | TO | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| `claude-opus-5-5-high` | PASS | PASS | PASS | PASS | 1/2 | PASS | PASS | PASS | 0/3 |
| `gemini-4-carbon-medium` | TO | PASS | PASS | TO | PASS | PASS | PASS | PASS | PASS |
| `gemini-4-carbon-low` | TO | PASS | PASS | TO | PASS | PASS | PASS | PASS | PASS |
| `gpt-6-luna` | PASS | 0/4 | PASS | 1/3 | 0/2 | 2/3 | 0/2 | PASS | 2/3 |

## 6. Stuck-Mode & Failure Taxonomy

| Failure Mode | Count | Share of Failures |
| :--- | ---: | ---: |
| `missing_deliverable` | 5 | 35.7% |
| `timeout` | 5 | 35.7% |
| `domain_logic_error` | 4 | 28.6% |
