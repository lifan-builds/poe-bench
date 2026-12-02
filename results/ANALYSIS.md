# PoE-Bench v0.1.0 — Empirical Findings & Roadmap to External v1.0

This analysis summarizes **168 zero-spoiler agentic trials** (`14 models × 12 offline tasks`) across the **GPT family (`8 models`)** and **Gemini 4 family (`6 models` spanning Neon, Hydrogen, and Carbon)** evaluated on **2026-12-02**. Raw trajectories are stored in [`poe_bench_v0.1.json`](poe_bench_v0.1.json); full tables are in [`LEADERBOARD.md`](LEADERBOARD.md).

## 1. Key Findings

### A. Cross-Family Accuracy vs. Execution Efficiency
| Family | Models | Trials | Mean Pass@1 | Mean Partial | Avg Turns | Avg Calls | Avg Tokens/Task | Avg Time/Task |
| :--- | ---: | ---: | :---: | :---: | ---: | ---: | ---: | ---: |
| **GPT** | 8 | 96 | **90.6%** | **94.1%** | **8.4** | **9.2** | **62,740** | **98.7s** |
| **Gemini 4** | 6 | 72 | 80.6% | 80.6% | 12.1 | 14.3 | 168,290 | 155.7s |

- **Top performers (12/12 = 100.0%):**
  1. `gemini-4-hydrogen-low` — **12/12**, fastest overall (**63.4s/task**), 1.74M total tokens.
  2. `gpt-6-astra` — **12/12**, most token-efficient 100% model (**585K total tokens**, 87.3s/task, 7.2 calls/task).
  3. `gpt-6.1-sol` — **12/12**, 95.8s/task, 710K total tokens.

### B. Distinct Failure Signatures: Latency/Batching (Gemini) vs. Domain Logic (GPT)
- **Gemini 4 had `0` domain logic errors when completing within budget (`58/58 = 100%` conditional accuracy),** but **`100%` of Gemini failures (`14/14`) were wall-clock timeouts.** Gemini averaged `12.1` turns (`+44%` over GPT) and `2.7×` more tokens per task because it explored sequentially with single-command turns rather than batching shell/Python pipelines.
- **Reasoning-effort inversion on Gemini 4:** Lower reasoning effort **outperformed** higher reasoning effort on every Gemini 4 line under identical wall-clock budgets:
  - Hydrogen: `low` **12/12 (63.4s)** > `high` **10/12 (115.3s)**
  - Carbon: `low` **10/12 (184.5s)** > `medium` **9/12 (203.7s)**
  - Neon: `low` **9/12 (177.3s)** > `high` **8/12 (190.2s)**
- **GPT family failures were predominantly genuine domain/tool errors:**
  - `gpt-6-luna` (`8/12`, 66.7%) reproduced three classic real-world PoE2 agent bugs: auditing the wrong skill group (`01`, missed `--skill-group 4` Verglas warning), mixing `es_ci` archetype flags with build-hydrated regexes (`07`), dropping `Witchhunter` from the Chinese `佣兵` Mercenary ascendancy list (`11`), and abandoning Task `04` after 4 CLI flag errors.
  - `gpt-5.6-luna` (`11/12`) also polluted build-hydrated Waystone hazards with `es_ci` flags on Task `07`.
  - `gpt-6.2-sol` (`11/12`) entered an 18-turn over-editing loop (`max_turns_exhausted`) hand-patching `coop_night.filter` on Task `10`.

### C. Four Observed Real-World "Stuck Modes" Captured by PoE-Bench
1. **Reinventing a built-in tool via brute-force Python (`04-budget-upgrade-frontier`, 50% pass rate):** Four models (`gpt-6.1-terra`, `gpt-6-sol`, `gemini-4-neon-low`, `gemini-4-hydrogen-high`) failed to discover `poe2 trade plan --offers` and wrote `itertools` + subprocess loops over `poe2 pob eval-item`, burning 300–458s and timing out.
2. **Redundant multi-slot re-probing (`02-pob-sixlink-swap-export`, 64.3% pass rate):** Five of six Gemini models looped across individual support slots `1..5` or ran extraneous `poe2 doctor`/XML diff checks after `--best-swap --dewater` had already solved the replacement, timing out before writing `upgraded_build.xml`.
3. **Cross-flag contamination (`07-waystone-regex-compiler`, 71.4% pass rate):** Smaller GPT models (`gpt-6-luna`, `gpt-5.6-luna`) combined `--archetype es_ci` and `--slot` in one call, corrupting the build-specific hazard set.
4. **Host filesystem leakage in non-containerized runs:** Trajectory forensics showed two models (`gpt-6.2-sol`, `gemini-4-carbon-medium`) inspecting `poe2`'s installed Python package source via `which poe2` / `sed`. Containerized execution (`Dockerfile`) closes this vector cleanly for external leaderboard submissions.

## 2. Concrete Improvements Needed for External Release (v0.1 → v1.0)

| Gap Observed in v0.1 | Concrete Fix for External v1.0 |
| :--- | :--- |
| **4 tasks saturated at 14/14 (`05`, `08`, `09`, `12`)** once a model finds the single right `poe2` subcommand | Keep 2–3 easy/medium floor tasks for tool-discovery calibration, and add **8+ genuinely hard open-ended synthesis tasks** targeting a `40%–70%` frontier ceiling: (a) open-ended PoB2 build repair (hit simultaneous DPS/EHP/Spirit/Mana/Resist targets via gear + tree + gem edits), (b) adversarial corrupted WeGame/CN XML normalization preserving exact `is` rules, (c) multi-stage crafting under a strict Exalted bankroll + `p80` tail-risk budget without naming the action, (d) two-player co-op Waystone + filter + boss-readiness joint audit, (e) contradictory PoB2 config traps (weapon-set Spirit double-counting + fake Rage vs real Rage + headhunter caveats). |
| **Timeout dominates Gemini failures (`73.9%` of all failures)** | Report **two headline tracks** (like SWE-bench / Terminal-Bench): **Standard Time-Budgeted Pass@1** (current wall-clock budgets) AND **Generous/Untimed Pass@1** (`2×` timeout) so accuracy and latency/batching efficiency are cleanly decoupled. |
| **Host-local sandbox allows `which poe2` source inspection** | Make Docker/Harbor container execution (`Dockerfile`) the default official submission mode with read-only compiled/site-packages isolation and disabled network (`--network none`). |
| **Single-seed `pass@1` only** | Support `--trials k` for `pass@1` + `pass^k` consistency (especially important for stochastic multi-turn loops like `gpt-6.2-sol` on Task 10). |
| **No tool-free baseline arm in the same leaderboard** | Add `--mode no-tools` (giving only `read_file`/`write_file`/`python3` without `poe2` on `PATH`) alongside `--mode with-poe2` to quantify exact tool lift per model family. |
