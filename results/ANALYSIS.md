# PoE-Bench v1.1.0 — Empirical Findings & Fairness Audit

This analysis synthesizes **446 total agent execution trials** across **15 frontier models** (`8` GPT, `7` Gemini 4) on **22 offline-deterministic Path of Exile 2 (Patch `0.5.5`) tasks**:

- **v1.1.0 Fair Hard-Core Head-to-Head (`9` Hardest Tasks × `13` Models = `117` Trials):** [`poe_bench_v1.1_hardcore.json`](poe_bench_v1.1_hardcore.json), [`LEADERBOARD_V1.1.md`](LEADERBOARD_V1.1.md)
- **v1.0.0 Full 20-Task Standard Track (`14` Models × `20` Tasks = `280` Trials) + Tool-Lift (`24` Trials):** [`poe_bench_v1.0.json`](poe_bench_v1.0.json), [`LEADERBOARD.md`](LEADERBOARD.md)
- **v1.0.0 `2.0×` Generous Timeout Ablation (`7` Trials):** [`poe_bench_v1.0_generous_2x.json`](poe_bench_v1.0_generous_2x.json)
- **v1.0.0 `pass^3` Multi-Trial Consistency (`18` Trials):** [`poe_bench_v1.0_passk.json`](poe_bench_v1.0_passk.json)

---

## 1. v1.1.0 Fair Hard-Core Benchmark — Gemini 4 Leads Accuracy (`100.0%` Finished, `92.1%` Pass@1)

In v1.0.0, tight `180–300s` wall clocks and `16–22` silent turn caps—combined with two genuine benchmark bugs we caught via trajectory auditing—heavily penalized thorough/slower-TTFT Gemini 4 models despite Gemini making **10× fewer wrong answers than GPT (`1` vs `10`)**.

After applying **100% model-agnostic v1.1.0 fixes** (fair `300–540s` / `20–32`-turn budgets, separate `llm_wait_sec` vs `tool_exec_sec` telemetry, a neutral `[Budget Notice]` footer when `<=5` turns or `<=75s` remain, fixing Task `18`'s prompt presets to match `poe2 wiki regex --help`, and fixing Task `17`'s offline pricing threshold so `--offline-prices` and default pricing agree), we re-ran all **9 hardest / discriminating tasks** (`02`, `04`, `07`, `13`, `16`, `17`, `18`, plus two new multi-constraint tasks `21` and `22`) across `7` Gemini 4 models and `6` GPT models (`117` trials):

### Family Summary (v1.1.0 Hard-Core, 9 Tasks)

| Family | Models | Best Models (`9/9`) | Mean Pass@1 | **Cond. Pass (No-TO)** | **Wrong Answers** | Mean Wall Time | LLM API Wait | Active Tool Time | Mean Tokens / Task |
| :--- | ---: | :--- | :---: | :---: | :---: | ---: | ---: | ---: | ---: |
| **Gemini 4** | 7 | `hydrogen-xhigh`, `hydrogen-high`, `neon-high`, `neon-low` | **92.1%** | **100.0% (`58/58`)** | **0 (`0/63`)** | 273.7s | 151.2s (`55%`) | 122.5s (`45%`) | 295,941 |
| **GPT** | 6 | `gpt-6-astra`, `gpt-6.2-astra`, `gpt-6.1-sol`, `gpt-6-sol` | 87.0% | 87.0% (`47/54`) | **7 (`7/54`)** | **113.1s** | **37.7s (`33%`)** | **75.4s (`67%`)** | **64,136** |

### Key v1.1.0 Findings
1. **Zero Wrong Answers Across All 63 Gemini 4 Hard-Core Trials:** Every Gemini 4 model—including `hydrogen-xhigh`, `hydrogen-high`, `hydrogen-low`, `neon-high`, `neon-low`, `carbon-medium`, and `carbon-low`—achieved **`100.0%` accuracy (`58/58`)** on every task it finished, with **`0` domain logic errors** and **`0` missing deliverables**.
2. **Reasoning Effort Now Scales Monotonically Inside Gemini 4:** Under fair budgets, `gemini-4-hydrogen-xhigh` (`9/9`, `170.4s`) and `gemini-4-hydrogen-high` (`9/9`, `185.9s`) both outperformed `gemini-4-hydrogen-low` (`8/9`, `244.8s`), and both `gemini-4-neon-high` (`9/9`) and `gemini-4-neon-low` (`9/9`) jumped from `65%` in v1.0 to **`100.0%`**.
3. **`71%` of the Wall-Clock Speed Gap Is Gateway/API Latency:** Separating `llm_wait_sec` from `tool_exec_sec` showed Gemini 4 spent **`151.2s/task`** waiting on LLM responses (`55%` of total time, `4.0×` GPT's `37.7s`), explaining why `gemini-4-carbon-*` still clipped 2 timeouts at `540s` despite `100%` finished accuracy.
4. **GPT's Real Edge Is Execution Efficiency (`2.4×` Faster, `4.6×` Fewer Tokens):** Top GPT models (`gpt-6-astra`, `gpt-6.2-astra`, `gpt-6.1-sol`, `gpt-6-sol`) matched Gemini's `9/9 (100.0%)` ceiling in `89–138s` and `~40–75K` tokens/task, while lower/older GPT tiers showed real accuracy gaps (`gpt-6.2-sol`: `8/9`, `1` wrong on Task `16`; `gpt-6-luna`: `3/9`, `6` wrong).

---

## 2. Three Real Benchmark Bugs Caught by Trajectory Auditing

Auditing counterintuitive model failures uncovered three genuine benchmark defects that were fixed cleanly before v1.1.0:

1. **Task `15` Zero-Delta EHP Tie (`v1.0`):** 3 of 4 original `borrow_slots.json` slots (`Body Armour`, `Amulet`, `Ring 1`) were identical between Day 2 and Day 3, causing a `0.0` EHP tie where 5 GPT + 3 Gemini models rightly answered `"None"`. Replacing slots with `["Weapon 1", "Helmet", "Gloves", "Body Armour"]` produced strictly unique `top_dps_slot="Weapon 1"`, `top_ehp_slot="Helmet"`, and non-zero synergy (`14/14` pass).
2. **Task `18` Prompt-vs-CLI Preset Mismatch (`v1.1`):** `instruction.md` asked for `breach_juicing`, `honour_speed`, and `es_ci`, whereas `poe2 wiki regex --help` defines `breach_juice`, `sekhema_speed_carry`, and `ci`. Because `poe2brain` silently fell back on unknown preset names, blind-echoing models passed while careful models that checked `--help` burned turns investigating the mismatch. Fixing Task `18` lifted Gemini 4 from **`0/6` → `7/7 (100%)`**.
3. **Task `17` Live-vs-Offline Price Leak (`v1.1`):** `solve.sh` omitted `--offline-prices` and fetched live prices (`1,843.8 Ex` → `"buy"`), while Gemini 4 obeyed the offline prompt rule and passed `--offline-prices` (`18.3–106.5 Ex` vs `250 Ex` → `"craft"`). Setting `buy_price_exalted = 10.0` and enforcing offline prices in both oracle and verifier lifted Gemini 4 from **`3/7` → `7/7 (100%)`**.

---

## 3. v1.0.0 Full 20-Task Ablations (Tool Lift, `2×` Timeout, and `pass^3`)

### 3.1 Zero-Memorization Tool Lift (`--mode no-tools`, `24` Trials)

Running 4 flagship models across 6 cross-pillar tasks (`01`, `06`, `07`, `09`, `13`, `17`) without `poe2` produced **`0/24 (0.0% Pass@1)`** across both families:

| Model | Family | `no-tools` Pass@1 | `no-tools` Partial | `with-poe2` Pass@1 (Same 6 Tasks) | Verified Tool Lift |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `gpt-6-astra` | GPT | 0/6 (0.0%) | 31.1% | **6/6 (100.0%)** | **+100.0 pp** |
| `gpt-6.2-sol` | GPT | 0/6 (0.0%) | 40.0% | **5/6 (83.3%)** | **+83.3 pp** |
| `gemini-4-hydrogen-low` | Gemini | 0/6 (0.0%) | 27.8% | **5/6 (83.3%)** | **+83.3 pp** |
| `gemini-4-neon-high` | Gemini | 0/6 (0.0%) | 0.0% | **6/6 (100.0%)** (v1.1 fair budget) | **+100.0 pp** |

### 3.2 `2.0×` Generous Timeout Recovery (`7` Trials, v1.0)
- `gemini-4-hydrogen-high`: recovered `2/2` v0.1 timeouts (`83.3% → 100.0%`, `+16.7 pp`).
- `gemini-4-neon-high`: recovered `3/4` v0.1 timeouts (`66.7% → 91.7%`, `+25.0 pp`).
- `gpt-6.2-sol` (Task `13` under v1.0 without budget countdown): failed `0/1` (`max_turns_exhausted` at `22t/33c`, `409.8s`), then passed in v1.1 (`17t`, `224.1s`) once the neutral budget countdown + output-redirection guidance was added.

### 3.3 Multi-Trial Consistency (`pass^3` on Tasks `04` & `13`, `18` Trials, v1.0 Timed)
- `gpt-6-astra`: **`100.0% pass^3`** (`6/6`, `97.8s` avg, `572K` tok).
- `gpt-6.2-sol`: **`50.0% pass^3`** (`3/6` — `3/3` Task `04`, `0/3` Task `13` pre-v1.1).
- `gemini-4-hydrogen-low`: **`0.0% pass^3`** (`1/6` — `1/3` Task `04`, `0/3` Task `13` pre-v1.1).
