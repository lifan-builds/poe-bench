# PoE-Bench v1.0.0 — Path of Exile 2 Agent Execution Benchmark

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Patch](https://img.shields.io/badge/PoE2%20Patch-0.5.5%20Forbidden%20Rites-d4a017.svg)](#task-suite)
[![Tasks](https://img.shields.io/badge/Tasks-20%20Offline%20Deterministic-2ea043.svg)](#task-suite)

**PoE-Bench** is a Terminal-Bench-style execution benchmark for evaluating tool-using AI agents on real, multi-step **Path of Exile 2 (Patch `0.5.5` — *Forbidden Rites*)** engineering workflows using [`poe2brain`](https://github.com/lifan-builds/poe2brain).

Unlike saturated single-turn trivia Q&A, PoE-Bench executes each model inside an isolated workspace with 4 neutral tools (`run_command`, `read_file`, `write_file`, `list_files`), zero CLI-recipe spoilers, and **engine-verified grading**: every deliverable (repaired PoB2 XML builds, healed `.filter` files, synthesized 44.1 kHz WAV soundpacks, `<=50`-char Waystone stash regexes, and structured JSON reports) is verified by running the real offline headless LuaJIT PoB2, ModPool, Waystone Regex, and Filter Validator engines.

---

## v1.0.0 Leaderboard Snapshot (14 Models × 20 Tasks = 280 Standard Trials)

Full breakdown: [`results/LEADERBOARD.md`](results/LEADERBOARD.md) · Deep empirical analysis: [`results/ANALYSIS.md`](results/ANALYSIS.md)

| Rank | Model | Family | Pass@1 (20 Tasks) | Cond. Pass (No-TO) | Timeouts | Avg Turns | Avg Time | Total Tokens |
| ---: | :--- | :--- | :---: | :---: | ---: | ---: | ---: | ---: |
| 1 | `gpt-6-astra` | GPT | **20/20 (100.0%)** | 100.0% | 0 | 8.4 | 77.3s | 1,041,115 |
| 2 | `gpt-6.1-sol` | GPT | **20/20 (100.0%)** | 100.0% | 0 | 8.5 | 82.3s | 1,201,569 |
| 3 | `gpt-6-sol` | GPT | **19/20 (95.0%)** | 100.0% | 1 | 7.7 | 87.2s | 1,270,732 |
| 4 | `gpt-5.6-luna` | GPT | **18/20 (90.0%)** | 90.0% | 0 | 10.0 | 93.8s | 2,114,610 |
| 5 | `gpt-6.2-astra` | GPT | **18/20 (90.0%)** | 94.7% | 1 | 7.5 | 82.2s | 827,778 |
| 6 | `gpt-6.1-terra` | GPT | **18/20 (90.0%)** | 94.7% | 1 | 7.3 | 91.5s | 983,937 |
| 7 | `gpt-6.2-sol` | GPT | **18/20 (90.0%)** | 94.7% | 1 | 9.5 | 112.0s | 1,997,170 |
| 8 | `gemini-4-hydrogen-low` | Gemini | **18/20 (90.0%)** | 94.7% | 1 | 11.8 | 87.9s | 3,751,888 |
| 9 | `gemini-4-hydrogen-high` | Gemini | **15/20 (75.0%)** | 83.3% | 2 | 12.2 | 118.8s | 3,851,396 |
| 10 | `gpt-6-luna` | GPT | **14/20 (70.0%)** | 70.0% | 0 | 9.2 | 80.7s | 1,349,149 |
| 11 | `gemini-4-carbon-low` | Gemini | **14/20 (70.0%)** | 100.0% | 6 | 12.7 | 204.0s | 3,926,055 |
| 12 | `gemini-4-neon-low` | Gemini | **13/20 (65.0%)** | 100.0% | 7 | 12.4 | 188.9s | 3,490,957 |
| 13 | `gemini-4-neon-high` | Gemini | **13/20 (65.0%)** | 92.9% | 6 | 12.2 | 191.1s | 3,412,251 |
| 14 | `gemini-4-carbon-medium` | Gemini | **13/20 (65.0%)** | 100.0% | 7 | 12.4 | 214.1s | 4,180,350 |

### Key Ablation Takeaways (`329` Total Trials)
- **Zero-Memorization Tool Lift (`--mode no-tools`, `24` trials):** All 4 flagship models (`gpt-6-astra`, `gpt-6.2-sol`, `gemini-4-hydrogen-low`, `gemini-4-neon-high`) scored **`0/6 (0.0% Pass@1)`** without `poe2`, yielding **`+33.3 pp` to `+100.0 pp`** verified tool lift when `poe2` is enabled.
- **Generous Timeout Recovery (`--timeout-scale 2.0`, `7` trials):** **`5/6 (83.3%)`** of Gemini 4 `high` v0.1 timeouts converted into full passes (`gemini-4-hydrogen-high`: `83.3% → 100.0%`; `gemini-4-neon-high`: `66.7% → 91.7%`), while `gpt-6.2-sol` still failed Task `13` (`max_turns_exhausted` at `22` turns / `409.8s`).
- **Multi-Trial Reliability (`--trials 3` `pass^3` on Tasks `04` & `13`, `18` trials):** `gpt-6-astra` achieved **`100.0% pass^3 (6/6)`**, `gpt-6.2-sol` **`50.0% (3/6)`**, and `gemini-4-hydrogen-low` **`0.0% (1/6)`**.

---

## Task Suite

All **20 tasks** are 100% offline, deterministic, zero-spoiler verified, and `20/20` oracle-verified (`solution/solve.sh` → `tests/test_outputs.py`):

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
| 17 | `17-craft-bankroll-tailrisk-decision` | Crafting | `hard` | Fractured-mod Whittling precedence + 25 Div bankroll `p90` tail-risk ruin buy-vs-craft decision |
| 18 | `18-atlas-coop-waystone-tablet-audit` | Atlas & Regex | `hard` | Two-player co-op Waystone brick union (`<=50` chars) + Breach Tablet & Sekhema Relic presets |
| 19 | `19-adversarial-pob-contradictions` | Headless PoB2 | `hard` | Three-build forensic triage: fake Rage vs backed `Eternal Rage`/`Lavianga's` + HC Chaos 2× ES traps |
| 20 | `20-cn-filter-build-e2e-synthesis` | Multi-Pillar Synthesis | `hard` | 4-stage pipeline: CN parse + filter heal + Spirit Walker CVD/night WAV studio + Waystone regex |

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
uv run poe-bench oracle --workers 4   # Verify all 20/20 reference oracles
```

### Run Model Benchmarks & Ablations
```bash
# Standard Timed track (with-poe2, 1.0x timeout)
uv run poe-bench run -m gpt-6-astra -m gemini-4-hydrogen-low --workers 4 --out results/run.json

# Tool-Lift baseline (--mode no-tools)
uv run poe-bench run --mode no-tools -m gpt-6-astra -t 01-pob-dewater-audit -t 09-filter-doctor-heal --out results/no_tools.json

# Generous Timeout track (2.0x wall-clock budget)
uv run poe-bench run --timeout-scale 2.0 -m gemini-4-neon-high -t 04-budget-upgrade-frontier --out results/generous.json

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
