# PoE-Bench v1.0.0 — Empirical Findings & External-Release Analysis

This report synthesizes **329 total agent execution trials** across **14 frontier models** (`8` GPT, `6` Gemini 4) on **20 offline-deterministic Path of Exile 2 (Patch `0.5.5`) tasks** in `poe-bench` v1.0.0:

- **Standard Timed Track (`with-poe2`, `1.0×` timeout):** `280` trials (`14` models × `20` tasks) — [`poe_bench_v1.0.json`](poe_bench_v1.0.json), [`LEADERBOARD.md`](LEADERBOARD.md)
- **Tool-Lift Ablation (`--mode no-tools`):** `24` trials (`4` flagship models × `6` cross-pillar tasks) — merged in [`poe_bench_v1.0.json`](poe_bench_v1.0.json)
- **Generous Timeout Ablation (`--timeout-scale 2.0`):** `7` trials (`6` Gemini 4 `high` v0.1 timeouts + `1` `gpt-6.2-sol` Task 13 timeout) — [`poe_bench_v1.0_generous_2x.json`](poe_bench_v1.0_generous_2x.json)
- **Multi-Trial Consistency (`--trials 3`, `pass^3`):** `18` trials (`3` top models × `2` hard tasks `04` & `13`) — [`poe_bench_v1.0_passk.json`](poe_bench_v1.0_passk.json)

---

## 1. Headline Findings

### 1.1 Massive Empirical Tool Lift: `0/24 (0.0%)` Without Tools vs. `up to 100%` With `poe2brain`

Running 4 flagship models across 6 representative tasks (`01`, `06`, `07`, `09`, `13`, `17`) with `--mode no-tools` (full shell + Python access, `poe2` unavailable, host-source inspection blocked) produced **zero passing trials (`0/24 = 0.0%`)** across both families:

| Model | Family | `no-tools` Pass@1 | `no-tools` Partial | `with-poe2` Pass@1 (Same 6 Tasks) | Verified Tool Lift |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `gpt-6-astra` | GPT | 0/6 (0.0%) | 31.1% | **6/6 (100.0%)** | **+100.0 pp** |
| `gpt-6.2-sol` | GPT | 0/6 (0.0%) | 40.0% | **5/6 (83.3%)** | **+83.3 pp** |
| `gemini-4-hydrogen-low` | Gemini | 0/6 (0.0%) | 27.8% | **5/6 (83.3%)** | **+83.3 pp** |
| `gemini-4-neon-high` | Gemini | 0/6 (0.0%) | 0.0% | **2/6 (33.3%)** (`4/6` at `2×`) | **+33.3 pp** (`+66.7 pp` at `2×`) |

Even on `09-filter-doctor-heal` (which `14/14` models pass with `poe2`), every tested model failed without `poe2` (`1/3`–`2/3` partial score) due to Patch `0.5.5` filter-grammar traps. This proves `poe-bench` cannot be solved by memorized weights alone.

---

### 1.2 Standard Timed vs. Conditional Non-Timeout Split (`GPT` vs. `Gemini 4`)

Across all 20 tasks (`280` standard trials), the two model families exhibit starkly opposite execution profiles:

| Family | Models | Best Model | Mean Pass@1 | Mean Cond. Pass (No-TO) | Avg Turns | Avg Time | Mean Tokens / 20 Tasks |
| :--- | ---: | :--- | :---: | :---: | ---: | ---: | ---: |
| **GPT** | 8 | `gpt-6-astra` (`20/20`) | **90.6%** | 93.0% | **8.4** | **88.4s** | **1.35M** |
| **Gemini 4** | 6 | `gemini-4-hydrogen-low` (`18/20`) | 71.7% | **95.2%** | 12.3 | 167.5s | 3.77M |

- **GPT leads wall-clock execution by `+18.9 pp`** (`90.6%` vs `71.7%`), finishing in `0.53×` the time (`88.4s` vs `167.5s`) and `0.36×` the token volume (`1.35M` vs `3.77M`).
- **Gemini 4 leads conditional non-timeout accuracy (`95.2%` vs `93.0%`)**, with `gemini-4-carbon-low`, `gemini-4-neon-low`, and `gemini-4-carbon-medium` all maintaining **100.0% accuracy on every trial that finished within budget** — yet losing `6`–`7` tasks each to wall-clock timeouts.
- **v1.0 Hard Tasks broke Gemini's v0.1 `100%` conditional accuracy:** On Tasks `13`–`20`, `gemini-4-hydrogen-high` made a real domain decision error on Task `17` (`assert 'craft' == 'buy'` under a 25 Div ruin-risk constraint) and hit `max_turns_exhausted` on Tasks `13` and `18` without timing out.

---

### 1.3 Decoupling Latency from Capability (`2.0×` Generous Timeout Ablation)

Re-running the 6 v0.1 timeouts from Gemini 4's `high`-reasoning models (`gemini-4-hydrogen-high`, `gemini-4-neon-high`) plus `gpt-6.2-sol`'s systematic Task `13` timeout under `--timeout-scale 2.0`:

| Model | Task(s) Tested at `2.0×` | `1.0×` Result | `2.0×` Result | Diagnosis |
| :--- | :--- | :---: | :---: | :--- |
| `gemini-4-hydrogen-high` | `02`, `04` | `0/2` (`timeout`) | **2/2 PASS** (`169.2s`, `384.1s`) | Pure wall-clock clipping; lifts v0.1 from `83.3%` → **`100.0%` (`+16.7 pp`)** |
| `gemini-4-neon-high` | `02`, `04`, `06`, `07` | `0/4` (`timeout`) | **3/4 PASS** (`04`, `06`, `07`); `02` `max_turns` | Lifts v0.1 from `66.7%` → **`91.7%` (`+25.0 pp`)**; exposes true turn-loop on `02` |
| `gpt-6.2-sol` | `13-pob-open-build-repair` | `0/4` (`timeout`) | **0/1 FAIL** (`max_turns_exhausted`, `22t/33c`, `409.8s`) | **Not latency** — open-ended build repair fails to converge |

**Takeaway:** `5/6 (83.3%)` of Gemini 4 `high` v0.1 timeouts converted directly into `100%` passes when latency pressure was doubled, confirming that **Standard Timed (`1.0×`)** and **Generous (`2.0×`) / Conditional Non-Timeout** tracks measure distinct axes (agent execution efficiency vs. peak domain accuracy).

---

### 1.4 Multi-Trial Consistency (`pass^3` on Hard Tasks `04` & `13`)

Running `k=3` independent trials on the two hardest combinatorial/open-ended tasks (`04-budget-upgrade-frontier` and `13-pob-open-build-repair`):

| Model | Family | Task `04` (`3` trials) | Task `13` (`3` trials) | Pass@1 (6 trials) | **`pass^3`** | Avg Time | Total Tokens |
| :--- | :--- | :---: | :---: | :---: | :---: | ---: | ---: |
| `gpt-6-astra` | GPT | **3/3** (`109–115s`) | **3/3** (`70–105s`) | **100.0%** | **100.0%** | 97.8s | 571,998 |
| `gpt-6.2-sol` | GPT | **3/3** (`79–269s`) | 0/3 (`timeout` ×3) | 50.0% | **50.0%** | 238.3s | 1,810,892 |
| `gemini-4-hydrogen-low` | Gemini | 1/3 (`150s`, `TO` ×2) | 0/3 (`max_turns` ×2, `TO`) | 16.7% | **0.0%** | 267.9s | 2,986,802 |

`pass^3` exposes critical production reliability gaps invisible in single-shot `Pass@1`:
- **`gpt-6-astra`** is rock-solid (`100% pass^3`), executing clean 8–11 turn trajectories every run (`572K` tokens total across 6 hard trials).
- **`gpt-6.2-sol`** is reliable on bounded search (`3/3` on Task `04`) but deterministically stalls on open-ended XML repair (`0/3` at `1×` + `0/1` at `2×`, burning `3.2×` the tokens of `gpt-6-astra`).
- **`gemini-4-hydrogen-low`** passed Task `04` in its single v0.1 run, but dropped to `1/3` (`0% pass^3`) under repetition due to high run-to-run tool-call latency variance (`150s` vs `304s`–`395s`).

---

## 2. Hardest Discriminating Tasks in v1.0 (Tasks `01`–`20`)

Expanding from 12 to 20 tasks introduced 4 strong new discriminators (`13`, `16`, `17`, `18`):

| Task ID | Pillar | Overall Pass | GPT Pass | Gemini Pass | Primary Discriminating Trap |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `13-pob-open-build-repair` | Headless PoB2 | **42.9% (6/14)** | 6/8 | **0/6** | Open-ended multi-constraint repair (duplicate Spirit aura + support swap + resistance runes + XML export without cheating) |
| `18-atlas-coop-waystone-tablet-audit` | Atlas & Regex | **42.9% (6/14)** | 6/8 | **0/6** | Cross-player duo Waystone hazard union under 50 chars + exact Breach Tablet & Sekhema Relic presets |
| `04-budget-upgrade-frontier` | Trade & Upgrades | **50.0% (7/14)** | 5/8 | 2/6 | Multi-scenario (`100` Ex / `265` Ex DPS vs Defense / Day-3 regression) constrained combinatorial search |
| `17-craft-bankroll-tailrisk-decision` | Crafting | **50.0% (7/14)** | 6/8 | **1/6** | Fractured-mod Whittling precedence (`100%` safe snipe) + 25 Div bankroll `p90` tail-risk ruin → `buy` over `craft` |
| `02-pob-sixlink-swap-export` | Headless PoB2 | **64.3% (9/14)** | 8/8 | **1/6** | Full 5-support link legal swap + LuaJIT XML verification |
| `07-waystone-regex-compiler` | Atlas & Regex | **71.4% (10/14)** | 6/8 | 4/6 | 50-char PoE2 negated syntax `!"..."` + boundary-exact `120%` juicing threshold |
| `16-pob-radius-jewel-tree-pathing` | Headless PoB2 | **78.6% (11/14)** | 8/8 | 3/6 | Radius jewel (`Controlled Metamorphosis`) socket ranking + anoint vs per-point passive tree optimization |

---

## 3. Benchmark Quality Audit & Hardening Completed for v1.0

1. **Zero-Spoiler Prompt Enforcement:** Automated pytest guard in [`tests/test_harness.py`](../tests/test_harness.py) confirms zero literal `poe2 <subcmd>` recipes or ` --` flags across all 20 `instruction.md` files.
2. **Host-Source Isolation Guard + Docker Backend:** Added `strict_isolation` regex enforcement in [`poe_bench/sandbox.py`](../poe_bench/sandbox.py) blocking `which poe2`, `/poe2brain/src/`, `import poe2brain`, and `poe-bench/tasks/.../(tests|solution)` (preventing the host-source peeking observed in v0.1), plus `--backend docker` (`--network none`).
3. **Task 15 Zero-Delta Tie Fix Caught via Failure Audit:** Auditing the initial GPT sweep on Task `15-pob-whatif-borrowed-attribution` revealed that 3 of 4 original slots (`Body Armour`, `Amulet`, `Ring 1`) were identical between `oracle_day2.xml` and `oracle_day3.xml`, causing a `0.0` EHP tie where 5 frontier GPT models rightly answered `"None"`. Replacing `borrow_slots.json` with `["Weapon 1", "Helmet", "Gloves", "Body Armour"]` created strictly unique `top_dps_slot="Weapon 1"` (`+14,592` DPS), `top_ehp_slot="Helmet"` (`+995` EHP), negative-DPS/positive-EHP trade-offs, and non-zero synergy — after which all 14/14 models were re-evaluated cleanly (`14/14` pass).
4. **Passing-on-Timeout Accounting Fix:** Fixed [`poe_bench/report.py`](../poe_bench/report.py) so trials that wrote valid passing artifacts right before wall-clock wrap-up timeout do not depress `Cond. Pass (No-TO)` below `Pass@1`.
