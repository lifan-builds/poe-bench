# PoE-Bench v1.1.0 — Path of Exile 2 Agent Execution Benchmark

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Patch](https://img.shields.io/badge/PoE2%20Patch-0.5.5%20Forbidden%20Rites-d4a017.svg)](#task-suite)
[![Tasks](https://img.shields.io/badge/Tasks-22%20Offline%20Deterministic-2ea043.svg)](#task-suite)

**PoE-Bench** is a Terminal-Bench-style execution benchmark for evaluating tool-using AI agents on real, multi-step **Path of Exile 2 (Patch `0.5.5` — *Forbidden Rites*)** engineering workflows using [`poe2brain`](https://github.com/lifan-builds/poe2brain).

Every model executes inside an isolated workspace with 4 neutral tools (`run_command`, `read_file`, `write_file`, `list_files`), zero CLI-recipe spoilers, strict host-source isolation, fair budgets with separate `llm_wait_sec` vs `tool_exec_sec` telemetry, and **engine-verified grading** via real offline headless LuaJIT PoB2, ModPool, Waystone Regex, and Filter Validator engines.

---

## v1.1.0 Fair Hard-Core Leaderboard (13 Models × 9 Hardest Tasks = 117 Trials)

Full v1.1.0 hard-core report: [`results/LEADERBOARD_V1.1.md`](results/LEADERBOARD_V1.1.md) · v1.0.0 20-task report: [`results/LEADERBOARD.md`](results/LEADERBOARD.md) · Empirical analysis: [`results/ANALYSIS.md`](results/ANALYSIS.md)

| Family | Models | Best Models (`9/9`) | Mean Pass@1 | Cond. Pass (No-TO) | Wrong Answers | Avg Wall Time | LLM Wait / Tool Exec |
| :--- | ---: | :--- | :---: | :---: | :---: | ---: | :---: |
| **Gemini 4** | 7 | `hydrogen-xhigh`, `hydrogen-high`, `neon-high`, `neon-low` | **92.1%** | **100.0% (`58/58`)** | **0 (`0/63`)** | 273.7s | 151.2s / 122.5s |
| **GPT** | 6 | `gpt-6-astra`, `gpt-6.2-astra`, `gpt-6.1-sol`, `gpt-6-sol` | 87.0% | 87.0% (`47/54`) | **7 (`7/54`)** | **113.1s** | **37.7s / 75.4s** |

| Rank | Model | Family | Pass@1 (9 Hard) | Cond. Pass (No-TO) | Wrong | Timeouts | Avg Turns | Avg Time | Total Tokens |
| ---: | :--- | :--- | :---: | :---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `gpt-6-astra` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 8.2 | 89.0s | 486,604 |
| 2 | `gpt-6.2-astra` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 8.6 | 90.4s | 333,476 |
| 3 | `gpt-6.1-sol` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 8.1 | 106.5s | 524,773 |
| 4 | `gpt-6-sol` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 8.4 | 137.5s | 677,312 |
| 5 | `gemini-4-hydrogen-xhigh` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 15.1 | 170.4s | 2,349,920 |
| 6 | `gemini-4-hydrogen-high` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 15.2 | 185.9s | 2,431,548 |
| 7 | `gemini-4-neon-low` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 14.8 | 247.0s | 2,707,922 |
| 8 | `gemini-4-neon-high` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 15.1 | 256.2s | 2,420,067 |
| 9 | `gpt-6.2-sol` | GPT | **8/9 (88.9%)** | 88.9% | 1 | 0 | 9.7 | 143.5s | 836,533 |
| 10 | `gemini-4-hydrogen-low` | Gemini | **8/9 (88.9%)** | 100.0% | 0 | 1 | 14.7 | 244.8s | 2,458,419 |
| 11 | `gemini-4-carbon-medium` | Gemini | **7/9 (77.8%)** | 100.0% | 0 | 2 | 15.9 | 385.4s | 3,220,790 |
| 12 | `gemini-4-carbon-low` | Gemini | **7/9 (77.8%)** | 100.0% | 0 | 2 | 16.9 | 426.0s | 3,055,623 |
| 13 | `gpt-6-luna` | GPT | **3/9 (33.3%)** | 33.3% | 6 | 0 | 9.1 | 111.9s | 604,669 |

### Key Ablation Takeaways (`446` Total Trials)
- **Zero-Memorization Tool Lift (`--mode no-tools`, `24` trials):** All 4 flagship models (`gpt-6-astra`, `gpt-6.2-sol`, `gemini-4-hydrogen-low`, `gemini-4-neon-high`) scored **`0/6 (0.0% Pass@1)`** without `poe2`, yielding **`+83.3 pp` to `+100.0 pp`** verified tool lift when `poe2` is enabled.
- **Fair Budget vs. Tight-Timeout Decoupling:** Under fair v1.1.0 budgets (`300–540s`, `20–32` turns, neutral budget countdown), Gemini 4 achieved **`0` wrong answers across all `63` hard-core trials (`100.0%` finished accuracy)** and led GPT on family Pass@1 (`92.1%` vs `87.0%`), while GPT led on speed (`2.4×` faster) and token efficiency (`4.6×` fewer tokens).
- **Multi-Trial Reliability (`--trials 3` `pass^3` on Tasks `04` & `13`, `18` trials):** `gpt-6-astra` achieved **`100.0% pass^3 (6/6)`** under strict `1.0×` timing.

---

## Task Suite

All **22 tasks** are 100% offline, deterministic, zero-spoiler verified, and `22/22` oracle-verified (`solution/solve.sh` → `tests/test_outputs.py`):

| # | Task ID | Pillar | Diff | Core Execution Challenge |
| :-: | :--- | :--- | :---: | :--- |
| 01 | `01-pob-dewater-audit` | Headless PoB2 | `medium` | Dewater inflated PoB config, isolate sustainable DPS, detect Spirit/attribute/bottleneck bugs |
| 02 | `02-pob-sixlink-swap-export` | Headless PoB2 | `medium` | Legal support swap on full 5-support link + live LuaJIT XML export verification |
| 03 | `03-pob-hc-survival-respec` | Headless PoB2 | `medium` | Hardcore rip-risk audit + gold-budgeted defensive passive respec ranking |
| 04 | `04-budget-upgrade-frontier` | Trade & Upgrades | `hard` | Multi-scenario (`100` Ex / `265` Ex DPS vs Defense / Day-3 regression) constrained gear frontier |
| 05 | `05-craft-midbench-rescue` | Crafting | `hard` | Partially finished multi-T1 rare rescue using `Omen of Whittling` (`0%` collateral vs `66.7%` Chaos brick) |
| 06 | `06-craft-buy-vs-craft-policy` | Crafting | `medium` | Patch `0.5.5` obsolete lever/base trap (`Expert ` prefix, removed Omens) + Buy-vs-Craft EV |
| 07 | `07-waystone-regex-compiler` | Atlas & Regex | `medium` | `<=50`-char PoE2 negated stash regex `!"..."` + boundary-exact `120%` juicing corpus check |
| 08 | `08-quadtab-dump-triage` | Trade & Upgrades | `medium` | Multi-item dump tab pricing/sorting under offline snapshot with zero fabricated prices |
| 09 | `09-filter-doctor-heal` | Loot Filters | `easy` | Repair all 7 PoE2 `0.5.5` loot-filter client-crash traps (`MapTier`, `SocketGroup`, `Continue`, etc.) |
| 10 | `10-filter-coop-cvd-studio` | Loot Filters | `hard` | Two-player build-aware Deuteranopia CVD filter + 2 AM `<2000 Hz` 44.1 kHz WAV soundpack |
| 11 | `11-cn-bilingual-normalization` | Roster & Localization | `medium` | Tencent CN spaced clipboard parsing + tri-locale gem/ascendancy/passive normalization |
| 12 | `12-day0-blind-theorycraft` | Day-0 Theorycraft | `hard` | Closed-book (`--blind`) starter theorycraft avoiding `STATIC_STACK_INFLATION` traps |
| 13 | `13-pob-open-build-repair` | Headless PoB2 | `hard` | Open-ended multi-constraint XML build repair (Spirit, resists, DPS >= 240k, anti-cheat verified) |
| 14 | `14-pob-progression-gold-diff` | Headless PoB2 | `hard` | Day-2 → Day-3 dewatered progression diff, exact Gold respec cost, and calc modifier breakdown |
| 15 | `15-pob-whatif-borrowed-attribution` | Headless PoB2 | `hard` | Non-destructive 4-slot what-if transplant with per-slot DPS/EHP attribution & synergy residual |
| 16 | `16-pob-radius-jewel-tree-pathing` | Headless PoB2 | `hard` | `Controlled Metamorphosis` radius-jewel socket optimization + anoint vs per-point passive tree ranking |
| 17 | `17-craft-bankroll-tailrisk-decision` | Crafting | `hard` | Fractured-mod Whittling precedence + offline bankroll tail-risk buy-vs-craft decision |
| 18 | `18-atlas-coop-waystone-tablet-audit` | Atlas & Regex | `hard` | Two-player co-op Waystone brick union (`<=50` chars) + Breach Tablet & Sekhema Relic presets |
| 19 | `19-adversarial-pob-contradictions` | Headless PoB2 | `hard` | Three-build forensic triage: fake Rage vs backed `Eternal Rage`/`Lavianga's` + HC Chaos 2× ES traps |
| 20 | `20-cn-filter-build-e2e-synthesis` | Multi-Pillar Synthesis | `hard` | 4-stage pipeline: CN parse + filter heal + Spirit Walker CVD/night WAV studio + Waystone regex |
| 21 | `21-pob-multi-slot-pareto-optimizer` | Trade & Upgrades | `hard` | Dual-objective multi-slot PoB2 Pareto search with prestige-wand and cross-slot resist-rescue traps |
| 22 | `22-pob-dual-build-forensic-parity` | Headless PoB2 | `hard` | Head-to-head Pinnacle dewatering, HC rip-risk, Spirit deficit, ES calc, and respec dossier |

---

## Quick Start

### Prerequisites
- Python 3.12+ & [`uv`](https://docs.astral.sh/uv/)
- Installed [`poe2brain`](https://github.com/lifan-builds/poe2brain) CLI (`poe2`) with pre-bootstrapped offline PoB2 runtime (`POE2BRAIN_POB2_DIR=$HOME/.cache/poe2brain/pob2`)
- An OpenAI-compatible inference endpoint (defaults to local gateway `http://127.0.0.1:18455/v1`; override via `--base-url` / `--api-key` or `OPENAI_BASE_URL` / `OPENAI_API_KEY`)

### Install & Verify
```bash
uv sync --extra dev
uv run pytest -v tests/test_harness.py
uv run poe-bench list
uv run poe-bench oracle --workers 4   # Verify all 22/22 reference oracles
```

### Run Model Benchmarks & Ablations
```bash
# Fair v1.1.0 benchmark run
uv run poe-bench run -m gemini-4-hydrogen-xhigh -m gpt-6-astra --workers 4 --out results/run.json

# Tool-Lift baseline (--mode no-tools)
uv run poe-bench run --mode no-tools -m gemini-4-neon-high -t 01-pob-dewater-audit -t 09-filter-doctor-heal --out results/no_tools.json

# Multi-trial stability (pass^3)
uv run poe-bench run --trials 3 -m gpt-6-astra -t 13-pob-open-build-repair --out results/passk.json

# Containerized isolation (--backend docker --network none)
docker build -t poe-bench:latest .
uv run poe-bench run --backend docker --docker-image poe-bench:latest -m gpt-6-astra --out results/docker_run.json

# Merge & generate Markdown leaderboard
uv run poe-bench merge results/run.json results/no_tools.json --out results/merged.json
uv run poe-bench report results/merged.json --out results/LEADERBOARD.md
uv run poe-bench inspect results/merged.json --failures-only
```

---

## License

`GPL-3.0-only` — Copyright (C) 2026 `lifan-builds`. See [`LICENSE`](LICENSE).
