# PoE-Bench v1.1.0 — Path of Exile 2 Agent Execution Benchmark

[![CI](https://img.shields.io/github/actions/workflow/status/lifan-builds/poe-bench/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/lifan-builds/poe-bench/actions/workflows/ci.yml)
[![Docker](https://img.shields.io/github/actions/workflow/status/lifan-builds/poe-bench/docker.yml?branch=main&style=flat-square&label=Docker%20Smoke%20Oracle)](https://github.com/lifan-builds/poe-bench/actions/workflows/docker.yml)
[![License: GPL-3.0-only](https://img.shields.io/badge/License-GPL--3.0--only-e11d48?style=flat-square)](LICENSE)
[![Game](https://img.shields.io/badge/Game-Path%20of%20Exile%202-d4a017.svg?style=flat-square)](#task-suite)
[![Tasks](https://img.shields.io/badge/Tasks-22%20Offline%20Deterministic-2ea043.svg?style=flat-square)](#task-suite)

**PoE-Bench** is a Terminal-Bench-style execution benchmark for evaluating tool-using AI agents on real, multi-step **Path of Exile 2 (PoE2)** engineering workflows using [`poe2brain`](https://github.com/lifan-builds/poe2brain).

- **Interactive Live Leaderboard:** https://poe2brain.clifan.com/bench/
- [22-task Astra Max tool-lift report](results/LEADERBOARD_ASTRA_MAX_TOOL_LIFT_22.md)
- **Patch 0.5.5 historical baselines** · **Full v1.1.0 3-Family Report:** [`results/LEADERBOARD_V1.1.md`](results/LEADERBOARD_V1.1.md) · **Full 20-Task v1.0.0 Report:** [`results/LEADERBOARD.md`](results/LEADERBOARD.md)
- **Empirical Analysis & Postmortem:** [`results/ANALYSIS.md`](results/ANALYSIS.md) · **Design Spec:** [`BENCHMARK_DESIGN.md`](BENCHMARK_DESIGN.md)

Every model executes inside an isolated workspace with 4 neutral tools (`run_command`, `read_file`, `write_file`, `list_files`), zero CLI-recipe spoilers, strict host-source isolation, separate `llm_wait_sec` vs `tool_exec_sec` telemetry, and **engine-verified grading** via real offline headless LuaJIT Path of Building 2, ModPoolEngine, PoE2 Regex Engine (`poe2_regex`), and FilterValidator (zero LLM-as-a-judge).

---

## v1.1.0 Fair Hard-Core Leaderboard (3 Families · 18 Models × 9 Hardest Tasks = 162 Trials)

| Family | Models | Best Models (`9/9`) | Mean Pass@1 | **Finished Accuracy (No-TO)** | **Wrong Answers** | Avg Wall Time | LLM Wait / Tool Exec | Avg Tokens / Task |
| :--- | ---: | :--- | :---: | :---: | :---: | ---: | :---: | ---: |
| **Claude 5.5** | 4 | `sonnet-5-5-low` (`86.4s`), `opus-5-5-low`, `sonnet-5-5-high` | **94.4%** | 94.4% (`34/36`) | 2 (`2/36`) | **108.8s** | 40.4s / **68.4s** | 191K |
| **Gemini 4** | 8 | `hydrogen-{xhigh,high}`, `neon-{xhigh,high,low}` | **93.1%** | **100.0% (`67/67`)** | **0 (`0/72`)** | 269.4s | 148.0s / 121.4s | 290K |
| **GPT-6** | 6 | `gpt-6-astra`, `gpt-6.2-astra`, `gpt-6.1-sol`, `gpt-6-sol` | 87.0% | 87.0% (`47/54`) | 7 (`7/54`) | 113.1s | **37.7s** / 75.4s | **64K** |

| Rank | Model | Family | Pass@1 (9 Hard) | Cond. Pass (No-TO) | Wrong | Timeouts | Avg Turns | Avg Time | Total Tokens |
| ---: | :--- | :--- | :---: | :---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `claude-sonnet-5-5-low` | Claude | **9/9 (100.0%)** | 100.0% | 0 | 0 | 9.7 | **86.4s** | 1,657,620 |
| 2 | `gpt-6-astra` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 8.2 | 89.0s | 486,604 |
| 3 | `gpt-6.2-astra` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 8.6 | 90.4s | **333,476** |
| 4 | `claude-opus-5-5-low` | Claude | **9/9 (100.0%)** | 100.0% | 0 | 0 | 9.8 | 97.1s | 1,464,216 |
| 5 | `gpt-6.1-sol` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 8.1 | 106.5s | 524,773 |
| 6 | `claude-sonnet-5-5-high` | Claude | **9/9 (100.0%)** | 100.0% | 0 | 0 | 10.9 | 113.7s | 2,171,440 |
| 7 | `gpt-6-sol` | GPT | **9/9 (100.0%)** | 100.0% | 0 | 0 | 8.4 | 137.5s | 677,312 |
| 8 | `gemini-4-hydrogen-xhigh` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 15.1 | 170.4s | 2,349,920 |
| 9 | `gemini-4-hydrogen-high` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 15.2 | 185.9s | 2,431,548 |
| 10 | `gemini-4-neon-xhigh` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 13.7 | 239.8s | 2,207,610 |
| 11 | `gemini-4-neon-low` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 14.8 | 247.0s | 2,707,922 |
| 12 | `gemini-4-neon-high` | Gemini | **9/9 (100.0%)** | 100.0% | 0 | 0 | 15.1 | 256.2s | 2,420,067 |
| 13 | `gpt-6.2-sol` | GPT | **8/9 (88.9%)** | 88.9% | 1 | 0 | 9.7 | 143.5s | 836,533 |
| 14 | `gemini-4-hydrogen-low` | Gemini | **8/9 (88.9%)** | 100.0% | 0 | 1 | 14.7 | 244.8s | 2,458,419 |
| 15 | `claude-opus-5-5-high` | Claude | **7/9 (77.8%)** | 77.8% | 2 | 0 | 10.0 | 138.0s | 1,589,045 |
| 16 | `gemini-4-carbon-medium` | Gemini | **7/9 (77.8%)** | 100.0% | 0 | 2 | 15.9 | 385.4s | 3,220,790 |
| 17 | `gemini-4-carbon-low` | Gemini | **7/9 (77.8%)** | 100.0% | 0 | 2 | 16.9 | 426.0s | 3,055,623 |
| 18 | `gpt-6-luna` | GPT | **3/9 (33.3%)** | 33.3% | 6 | 0 | 9.1 | 111.9s | 604,669 |

### Key Empirical Findings (`506` Total Verified Trials)
- **Zero-Memorization Tool Lift (`--mode no-tools`, `60` symmetric paired trials across all 3 families):** All 5 flagship models (`gpt-6-astra`, `gpt-6.2-sol`, `gemini-4-hydrogen-low`, `gemini-4-neon-high`, `claude-sonnet-5-5-low`) scored **`0/6 (0.0% Pass@1)`** (`0/30` combined) without `poe2brain`, rising to **`29/30 (96.7%)`** (`6/6` on 4 flagships, `5/6` on `gemini-4-neon-high`) with `poe2brain` — **`+83.3 pp` to `+100.0 pp`** verified tool lift.
- **Three Distinct Family Profiles:** **Gemini 4** is the only family with **`0` wrong answers (`67/67 = 100.0%` finished accuracy)**; **Claude 5.5** leads raw hard-core Pass@1 (`94.4%`) and wall-clock speed (`claude-sonnet-5-5-low`: `9/9` in `86.4s`); **GPT-6** uses **`3.0×–4.5×` fewer tokens** (`64K`/task; `gpt-6.2-astra` solved `9/9` in `333K` total tokens).
- **Multi-Trial Reliability (`--trials 3` `pass^3` on Tasks `04` & `13`, `24` trials across all 3 families under strict 300s / 22-turn budgets):** Both `gpt-6-astra` (`97.8s` avg, `572K` tok) and `claude-sonnet-5-5-low` (`144.6s` avg, `3.11M` tok) achieved **`100.0% pass^3 (6/6)`**, vs `gpt-6.2-sol` (`50.0%`, `3/6`) and `gemini-4-hydrogen-low` (`0.0%`, `1/6` timed out under strict 300s/22t).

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
| 06 | `06-craft-buy-vs-craft-policy` | Crafting | `medium` | Obsolete lever/base trap (`Expert ` prefix, removed Omens) + Buy-vs-Craft EV |
| 07 | `07-waystone-regex-compiler` | Atlas & Regex | `medium` | `<=50`-char PoE2 negated stash regex `!"..."` + boundary-exact `120%` juicing corpus check |
| 08 | `08-quadtab-dump-triage` | Trade & Upgrades | `medium` | Multi-item dump tab pricing/sorting under offline snapshot with zero fabricated prices |
| 09 | `09-filter-doctor-heal` | Loot Filters | `easy` | Repair all 7 PoE2 loot-filter client-crash traps (`MapTier`, `SocketGroup`, `Continue`, etc.) |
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
- Installed [`poe2brain`](https://github.com/lifan-builds/poe2brain) CLI (`poe2 >= 0.5.0`, run `poe2 bootstrap pob2` once to bootstrap headless PoB2) — or use the prebuilt Docker image `ghcr.io/lifan-builds/poe-bench:latest`
- Any OpenAI-compatible inference endpoint configured via `OPENAI_BASE_URL` and `OPENAI_API_KEY` (OpenAI, Gemini OpenAI-compat, OpenRouter, LiteLLM, vLLM, etc.)

### Install & Verify
```bash
git clone https://github.com/lifan-builds/poe-bench.git && cd poe-bench
uv sync --extra dev
uv run pytest -v tests/test_harness.py
uv run poe-bench list
uv run poe-bench oracle --workers 4   # Verify all 22/22 deterministic oracles
```

### Run Benchmarks, Ablations, Scrubbing & Exports
```bash
export OPENAI_BASE_URL="https://api.openai.com/v1"
export OPENAI_API_KEY="sk-..."

# Run models on PoE-Bench
uv run poe-bench run -m <model-id> --workers 4 --out results/raw.json

# Tool-Lift baseline (--mode no-tools)
uv run poe-bench run --mode no-tools -m <model-id> -t 01-pob-dewater-audit -t 09-filter-doctor-heal --out results/no_tools.json

# Multi-trial stability (pass^3)
uv run poe-bench run --trials 3 -m <model-id> -t 13-pob-open-build-repair --out results/passk.json

# Containerized isolation (--backend docker --network none)
docker build -t poe-bench:latest .
uv run poe-bench run --backend docker --docker-image poe-bench:latest -m <model-id> --out results/docker_run.json

# Scrub local paths & export for PR submission, Harbor (Terminal-Bench), or Hugging Face Datasets
uv run poe-bench scrub results/raw.json --drop-events --out results/submission.json
uv run poe-bench export --format harbor --out dist/harbor_tasks
uv run poe-bench export --format hf --out dist/hf_dataset
```

Full scrubbed per-turn trajectories (`.json.gz`), Harbor task bundles, and Hugging Face Dataset archives are attached to the [GitHub `v1.1.0` Release](https://github.com/lifan-builds/poe-bench/releases). See [`CONTRIBUTING.md`](CONTRIBUTING.md) to submit a new model or task.

---

## License

`GPL-3.0-only` — Copyright (C) 2026 `lifan-builds`. See [`LICENSE`](LICENSE).
