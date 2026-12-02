# PoE-Bench

**PoE-Bench** is a Terminal-Bench-style, 100% offline-deterministic AI agent execution benchmark for **Path of Exile 2 (Patch `0.5.5` / `Forbidden Rites`)**.

Unlike static Q&A trivia evaluations, every task in `poe-bench` places an autonomous agent inside an isolated `/workspace` directory containing real PoE2 game artifacts (PoB2 XML builds, archived instant-buyout JSON offers, broken legacy `.filter` files, quad-tab clipboard dumps, Tencent `zh-CN` clipboard text, and Day-0 patch specs) with access to shell tools and the offline `poe2` (`poe2brain`) CLI. Deliverables are verified programmatically by standalone `pytest` verifiers running the real offline PoE2 engines (headless LuaJIT Path of Building 2, `FilterValidator`, `WaystoneRegexEngine`, `ModPoolEngine`, `plan_budget_upgrades`, and `day0_probe`).

## Headline Results (`v0.1.0`, Zero-Spoiler Prompts)

Evaluated across **14 models** (`8` GPT family + `6` Gemini 4 family) × **12 tasks** (**168 trials**, `100%` offline, zero CLI command/flag spoilers in task prompts). Full report: [`results/LEADERBOARD.md`](results/LEADERBOARD.md) · Deep failure analysis: [`results/ANALYSIS.md`](results/ANALYSIS.md).

| Rank | Model | Family | Pass@1 | Partial Score | Avg Turns | Avg Calls | Avg Time | Total Tokens | Top Failure Mode |
| ---: | :--- | :--- | :---: | :---: | ---: | ---: | ---: | ---: | :--- |
| 1 | `gemini-4-hydrogen-low` | Gemini | **12/12 (100.0%)** | 100.0% | 10.9 | 14.3 | **63.4s** | 1,739,209 | `none` |
| 2 | `gpt-6-astra` | GPT | **12/12 (100.0%)** | 100.0% | 8.2 | 7.2 | 87.3s | **585,147** | `none` |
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

**Family Summary:**
- **GPT family (`8` models):** `90.6%` mean Pass@1 (`94.1%` partial), `8.4` avg turns, `62.7K` avg tokens/task, `98.7s` avg time.
- **Gemini 4 family (`6` models):** `80.6%` mean Pass@1 (`100%` conditional accuracy on completed trials — all `14/14` Gemini failures were wall-clock timeouts from sequential unbatched turns; `low` reasoning effort outperformed `high`/`medium` across Hydrogen, Carbon, and Neon!).

## Task Catalog (12 Offline Tasks)

| ID | Pillar | Diff | Pass Rate (14 Models) | Real-World Stuck Modes Tested |
| :--- | :--- | :---: | :---: | :--- |
| `01-pob-dewater-audit` | Headless PoB2 | `medium` | 92.9% | Stale XML headers, wrong `skill_group`, over-stripping sustainable Rage / `Lavianga's Spirits` |
| `02-pob-sixlink-swap-export` | Headless PoB2 | `medium` | 64.3% | Adding 6th support to full link, broken XML mutation without LuaJIT round-trip verification |
| `03-pob-hc-survival-respec` | Headless PoB2 | `medium` | 85.7% | Un-dewatered Max Hits, stale Tacati Soul Core math, PoE1 Orb of Regret confusion |
| `04-budget-upgrade-frontier` | Trade & Upgrades | `hard` | **50.0%** | Infeasible resist-breaking 1 Ex ring, DPS vs Defence objective switch, Day-2 wand regression on Day-3, tool discovery vs brute force |
| `05-craft-midbench-rescue` | Crafting | `hard` | 100.0% | Raw Chaos bricking T1 mods (75% risk) vs 0%-collateral Whittling, exact Exalt mod-pool weights |
| `06-craft-buy-vs-craft-policy` | Crafting | `medium` | 92.9% | Removed `0.4`/`0.5` levers (`Homogenising`, `Recombinator`), stale `Expert ` bases, PoE1 75% Block cap |
| `07-waystone-regex-compiler` | Atlas & Regex | `medium` | 71.4% | `!` inside quotes, `>50`-char overflow, boundary off-by-one juicing regex, cross-flag contamination |
| `08-quadtab-dump-triage` | Trade & Upgrades | `medium` | 100.0% | Multi-item dump splitting, `Unidentified (Tier 4)` / `Desecrated` / `Fractured` / stack-size parsing |
| `09-filter-doctor-heal` | Loot Filters | `easy` | 100.0% | All 7 PoE2 `0.5.5` client-crash `.filter` traps (`MapTier`, `Expert `, singular classes, `Continue`) |
| `10-filter-coop-cvd-studio` | Loot Filters | `hard` | 85.7% | Multi-slot co-op union, Deuteranopia CVD palette, 2 AM `<2kHz` WAV synthesis & soundpath validation |
| `11-cn-bilingual-normalization` | Roster & Localization | `medium` | 92.9% | Tencent `zh-CN` spaced clipboard headers, CN nicknames (`古灵`, `冰凇`), verified tri-locale passive names |
| `12-day0-blind-theorycraft` | Day-0 Theorycraft | `hard` | 100.0% | Strict `--blind` `0_4→0_5` tree diff without ladder leakage, `STATIC_STACK_INFLATION`, unlock-aware L90 probes |

## Quickstart

```bash
# 1. Install dependencies (requires poe2brain CLI installed or sibling ../poe2brain/.venv/bin/poe2)
uv sync --extra dev

# 2. Validate task registry, zero-spoiler checks, and harness tests
uv run pytest -v tests/test_harness.py
uv run ruff check .

# 3. Verify 100% pass rate on all 12 reference oracle solutions (solution/solve.sh)
uv run poe-bench oracle --workers 4

# 4. Run models against any OpenAI-compatible endpoint (OpenAI, Gemini proxy, OpenRouter, vLLM, QuotaSwitch)
uv run poe-bench run \
  --base-url http://127.0.0.1:18455/v1 \
  --api-key quotaswitch-local \
  --model gemini-4-hydrogen-low \
  --model gpt-6-astra \
  --workers 4 \
  --out results/my_run.json \
  --report results/MY_LEADERBOARD.md

# 5. Inspect failing trajectories & stuck diagnostics
uv run poe-bench inspect results/my_run.json
```

## Attribution & License

Licensed under `GPL-3.0-only` (matching bundled offline Path of Exile 2 fixtures from [`poe2brain`](https://github.com/lifan-builds/poe2brain) by `lifan-builds`). See [`BENCHMARK_DESIGN.md`](BENCHMARK_DESIGN.md) for architecture, isolation guarantees, and the v1.0 release roadmap.
