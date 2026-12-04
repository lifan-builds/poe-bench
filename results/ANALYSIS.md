# PoE-Bench v1.1.0 — Empirical Findings & Fairness Audit

This analysis synthesizes **506 unique agent execution trials** across **20 frontier models** (`8` GPT-6/5.6, `8` Gemini 4, `4` Claude 5.5) on **22 offline-deterministic Path of Exile 2 (Patch `0.5.5`) tasks**:

- **v1.1.0 Fair Hard-Core Head-to-Head (`9` Hardest Tasks × `18` Models = `162` Trials):** [`poe_bench_v1.1_hardcore.json`](poe_bench_v1.1_hardcore.json), [`LEADERBOARD_V1.1.md`](LEADERBOARD_V1.1.md)
- **v1.1.0 3-Family Symmetric Tool-Lift (`5` Flagship Models × `6` Cross-Pillar Tasks × `2` Modes = `60` Paired Trials):** [`poe_bench_v1.1_tool_lift.json`](poe_bench_v1.1_tool_lift.json)
- **v1.0.0 Full 20-Task Standard Track (`14` Models × `20` Tasks = `280` Trials + `24` `no-tools`):** [`poe_bench_v1.0.json`](poe_bench_v1.0.json), [`LEADERBOARD.md`](LEADERBOARD.md)
- **v1.0.0 `2.0×` Generous Timeout Ablation (`7` Trials):** [`poe_bench_v1.0_generous_2x.json`](poe_bench_v1.0_generous_2x.json)
- **3-Family `pass^3` Multi-Trial Consistency (`4` Models × `2` Hard Tasks × `3` Trials = `24` Trials, strict 300s / 22t):** [`poe_bench_v1.0_passk.json`](poe_bench_v1.0_passk.json)

Full scrubbed per-turn trajectories (`.json.gz`), Harbor bundles, and Hugging Face Dataset exports are attached to the `v1.1.0` GitHub Release.

---

## 1. v1.1.0 3-Family Hard-Core Benchmark (Claude 5.5 vs. Gemini 4 vs. GPT-6)

In v1.0.0, tight `180–300s` wall clocks and `16–22` silent turn caps—combined with two genuine benchmark bugs caught via trajectory auditing—heavily penalized thorough/slower-TTFT Gemini 4 models despite Gemini making **10× fewer wrong answers than GPT (`1` vs `10`)**.

After applying **100% model-agnostic v1.1.0 fixes** (fair `300–540s` / `20–32`-turn budgets, separate `llm_wait_sec` vs `tool_exec_sec` telemetry, a neutral `[Budget Notice]` footer when `<=5` turns or `<=75s` remain, fixing Task `18`'s prompt presets to match `poe2 wiki regex --help`, and fixing Task `17`'s offline pricing threshold), we benchmarked **all 3 frontier families (`18` models)** head-to-head across the **9 hardest / discriminating tasks** (`02`, `04`, `07`, `13`, `16`, `17`, `18`, plus new multi-constraint Tasks `21` and `22`):

| Family | Models | Best Models (`9/9`) | Mean Pass@1 | **Finished Accuracy (No-TO)** | **Wrong Answers** | Avg Wall Time | LLM API Wait | Active Tool Time | Mean Tokens / Task |
| :--- | ---: | :--- | :---: | :---: | :---: | ---: | ---: | ---: | ---: |
| **Claude 5.5** | 4 | `sonnet-5-5-low` (`86.4s`), `opus-5-5-low`, `sonnet-5-5-high` | **94.4%** | 94.4% (`34/36`) | 2 (`2/36`) | **108.8s** | 40.4s (`37%`) | **68.4s (`63%`)** | 191,176 |
| **Gemini 4** | 8 | `hydrogen-{xhigh,high}`, `neon-{xhigh,high,low}` | **93.1%** | **100.0% (`67/67`)** | **0 (`0/72`)** | 269.4s | 148.0s (`55%`) | 121.4s (`45%`) | 289,610 |
| **GPT-6** | 6 | `gpt-6-astra`, `gpt-6.2-astra`, `gpt-6.1-sol`, `gpt-6-sol` | 87.0% | 87.0% (`47/54`) | 7 (`7/54`) | 113.1s | **37.7s (`33%`)** | 75.4s (`67%`) | **64,136** |

### Key 3-Family Findings
1. **Gemini 4 Is the Only Family with `0` Wrong Answers Across All 72 Hard-Core Trials (`67/67 = 100.0%` Finished Accuracy):** All three Neon tiers (`xhigh`, `high`, `low`) and both upper Hydrogen tiers (`xhigh`, `high`) scored **`9/9 (100.0%)`** with monotonic reasoning scaling (`hydrogen-xhigh` `170.4s` & `hydrogen-high` `185.9s` beat `hydrogen-low` `8/9`). Separating `llm_wait_sec` from `tool_exec_sec` showed Gemini spent **`148.0s/task` (`55%`)** waiting on upstream API inference (`3.9×` GPT's `37.7s`), accounting for all 5 timeouts on `carbon-*` / `hydrogen-low`.
2. **Claude 5.5 Leads Raw Hard-Core Pass@1 (`94.4%`) and Fastest `9/9` Execution (`86.4s`):** `claude-sonnet-5-5-low` (`86.4s`), `claude-opus-5-5-low` (`97.1s`), and `claude-sonnet-5-5-high` (`113.7s`) all achieved **`9/9 (100.0%)`** with `0` timeouts and the lowest active tool execution time (`68.4s`). Only `claude-opus-5-5-high` dropped 2 tasks (`16` wrote `pct` into `value_delta`; `22` finished without writing `dual_forensic_report.json`).
3. **GPT-6 Leads Token Efficiency by `3.0×–4.5×` (`64K` Tokens/Task):** `gpt-6-astra` (`89.0s`), `gpt-6.2-astra` (`90.4s`, `333K` total tokens across 9 hard tasks!), `gpt-6.1-sol`, and `gpt-6-sol` all hit **`9/9 (100.0%)`** with `0` timeouts, while `gpt-6.2-sol` (`8/9`, `1` wrong on Task `16`) and `gpt-6-luna` (`3/9`, `6` wrong) created sharp intra-family spread.

---

## 2. Three Real Benchmark Bugs Caught by Trajectory Auditing

1. **Task `15` Zero-Delta EHP Tie (`v1.0`):** 3 of 4 original `borrow_slots.json` slots (`Body Armour`, `Amulet`, `Ring 1`) were identical between Day 2 and Day 3, causing a `0.0` EHP tie where 5 GPT + 3 Gemini models rightly answered `"None"`. Replacing slots with `["Weapon 1", "Helmet", "Gloves", "Body Armour"]` produced strictly unique `top_dps_slot="Weapon 1"`, `top_ehp_slot="Helmet"`, and non-zero synergy (`14/14` pass).
2. **Task `18` Prompt-vs-CLI Preset Mismatch (`v1.1`):** `instruction.md` asked for `breach_juicing`, `honour_speed`, and `es_ci`, whereas `poe2 wiki regex --help` defines `breach_juice`, `sekhema_speed_carry`, and `ci`. Fixing Task `18` lifted Gemini 4 from **`0/6` → `8/8 (100%)`**.
3. **Task `17` Live-vs-Offline Price Leak (`v1.1`):** `solve.sh` omitted `--offline-prices` and fetched live prices (`1,843.8 Ex` → `"buy"`), while Gemini 4 obeyed the offline rule (`18.3–106.5 Ex` vs `250 Ex` → `"craft"`). Setting `buy_price_exalted = 10.0` and enforcing offline prices lifted Gemini 4 from **`3/7` → `8/8 (100%)`**.

---

## 3. Zero-Memorization Tool Lift (`--mode no-tools`, `60` Symmetric Paired Trials Across All 3 Families)

Running 5 flagship models across 6 cross-pillar tasks (`01`, `06`, `07`, `09`, `13`, `17`) with full bash + Python access (`poe2` unavailable, host-source inspection blocked) produced **`0/30 (0.0% Pass@1)`**, rising to **`29/30 (96.7%)`** with `poe2brain` enabled ([`poe_bench_v1.1_tool_lift.json`](poe_bench_v1.1_tool_lift.json)):

| Model | Family | `no-tools` Pass@1 | `no-tools` Partial | `with-poe2` Pass@1 (Same 6 Tasks) | Verified Tool Lift |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `claude-sonnet-5-5-low` | Claude | 0/6 (0.0%) | 36.7% | **6/6 (100.0%)** | **+100.0 pp** |
| `gemini-4-hydrogen-low` | Gemini | 0/6 (0.0%) | 27.8% | **6/6 (100.0%)** | **+100.0 pp** |
| `gpt-6-astra` | GPT | 0/6 (0.0%) | 31.1% | **6/6 (100.0%)** | **+100.0 pp** |
| `gpt-6.2-sol` | GPT | 0/6 (0.0%) | 40.0% | **6/6 (100.0%)** | **+100.0 pp** |
| `gemini-4-neon-high` | Gemini | 0/6 (0.0%) | 0.0% | **5/6 (83.3%)** *(passes `06` at 2.0× in 128s)* | **+83.3 pp** |

---

## 4. `2.0×` Generous Timeout & 3-Family `pass^3` Multi-Trial Consistency

- **`2.0×` Generous Timeout (`7` trials):** `5/6 (83.3%)` of Gemini 4 `high` v1.0 timeouts converted into passes (`gemini-4-hydrogen-high`: `83.3% → 100.0%`; `gemini-4-neon-high`: `66.7% → 91.7%`), while `gpt-6.2-sol` failed Task `13` (`max_turns_exhausted` at `22t`) before the v1.1 neutral budget countdown resolved it (`17t` PASS in v1.1).
- **3-Family `pass^3` Stability (`24` trials on Tasks `04` & `13` under strict 300s / 22-turn caps):**
  - `gpt-6-astra` (GPT): `04` `3/3`, `13` `3/3` → **`100.0% pass^3 (6/6)`** (`97.8s` avg, `572K` total tokens)
  - `claude-sonnet-5-5-low` (Claude): `04` `3/3`, `13` `3/3` → **`100.0% pass^3 (6/6)`** (`144.6s` avg, `3.11M` total tokens)
  - `gpt-6.2-sol` (GPT): `04` `3/3`, `13` `0/3` → **`50.0% pass^3 (3/6)`** (`238.3s` avg)
  - `gemini-4-hydrogen-low` (Gemini): `04` `1/3`, `13` `0/3` → **`0.0% pass^3 (1/6)`** (`267.9s` avg under strict 300s/22t; passes `13` under v1.1 budgets)
