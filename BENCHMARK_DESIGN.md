# PoE-Bench Design Document

## 1. Motivation: Beyond Saturated Q&A Benchmarks

Earlier evaluation (`PoE2Bench-0.5.5`) measured single-turn Q&A accuracy without vs. with `poe2brain`, where a single frontier model already achieved `100%` (`22/22`) once given CLI access. That proved tool augmentation works, but **saturated Q&A cannot measure where AI agents actually get stuck in real Path of Exile 2 workflows**.

In real PoE2 usage, agents fail on **stateful, multi-step, constraint-laden execution tasks**:
- Reading stale cached `<PlayerStat>` headers in PoB2 XML instead of invoking headless LuaJIT calculations.
- Managing multiple persisted PoB2 slots (`--slot`) or forgetting `--skill-group N` on multi-link characters.
- Over-stripping sustainable buffs (`Eternal Rage`, constant-effect `Lavianga's Spirits`) OR failing to strip fake PoB-warrior padding (`conditionBeenHitRecently`, `conditionEnemyBlinded`).
- Trying to add a 6th support to an already-full 5-support link instead of running a legal `--best-swap --dewater` replacement and verifying the mutated XML in LuaJIT PoB2.
- Picking individually attractive gear upgrades that silently break resistance caps, EHP floors, Spirit, or mana — or reusing Day-2 item intuition on a Day-3 character where that item loses DPS.
- Recommending raw `Chaos Orb` or `Sinistral Crystallisation` on a partially finished multi-T1 rare (66.7%–75.0% collateral brick risk!) instead of `Omen of Whittling` (`0%` collateral, sniping lowest `required_level` non-fractured mod).
- Hallucinating removed Patch `0.4`/`0.5` levers (`Omen of Homogenising Exaltation`, `Omen of Recombination`), PoE1 currencies (`Orb of Scouring`, `Orb of Alteration`), stale `0.1` `Expert ` base prefixes, or PoE1 `75%` passive Block caps.
- Emitting Waystone stash regexes exceeding 50 characters, placing `!` inside quotes (`"!..."`), or slipping on boundary thresholds (`119%` vs `120%`).
- Emitting `.filter` files that crash PoE2 client load (missing one of the 7 filter crash traps) or failing to validate generated `CustomAlertSound` WAV assets.
- Failing on Tencent Chinese (`zh-CN`) spaced clipboard headers or inventing fake translations instead of querying official tri-locale gamedata.
- Leaking post-launch ladder meta during Day-0 closed-book (`--blind`) theorycrafting or falling for `STATIC_STACK_INFLATION` on temporary-stack notables (`Acolyte of Chayula`).

## 2. Terminal-Bench-Style Architecture

Every task in `tasks/<task-id>/` follows the standard Terminal-Bench / Harbor layout:

```
tasks/<task-id>/
├── task.yaml             # Metadata, pillar, difficulty, timeout, max_turns, stuck_modes_tested, deliverables
├── instruction.md        # Self-contained prompt with exact output artifact paths & schemas (zero answer leakage)
├── workspace/            # Read-only seed files copied into a fresh temp workspace per trial
├── tests/
│   └── test_outputs.py   # Deterministic pytest verifier grading workspace artifacts via live offline PoE2 engines
└── solution/
    └── solve.sh          # Reference oracle script guaranteed to pass 100% of test_outputs.py
```

### Isolation & Fairness Guarantees
1. **100% Offline & Deterministic:** Zero live trade API calls, zero drifting currency prices, zero web search. All PoB2 XML builds, archived instant-buyout JSON offers, clipboard dumps, and legacy filters are staged locally.
2. **Per-Trial Sandbox Isolation & Host-Source Guard:** Every `(model, task, mode, trial_index)` trial runs in a fresh temporary `/workspace` with an isolated `POE2BRAIN_CACHE_DIR` (sharing the read-only pre-bootstrapped `POE2BRAIN_POB2_DIR` runtime). `strict_isolation` blocks inspecting host `poe2brain` source, Python internals, or task verifier/oracle files (`--backend docker` adds full `--network none` container isolation). All PoB2 socket daemon / LuaJIT child processes spawned by a trial are cleanly reaped on teardown.
3. **Engine-Verified Grading (Zero Brittle Prose Matching):** Instead of regex-scoring essay text, `test_outputs.py` executes the actual offline `poe2brain` engines (`BuildService`, `FilterValidator`, `WaystoneRegexEngine`, `ModPoolEngine`, `plan_budget_upgrades`, `probe_ascendancy_day0`) to verify mutated XML builds, healed `.filter` files, synthesized `.wav` packs, regex corpus match accuracy, and structured JSON answers (with content-addressed ground-truth caching for fast re-verification).
4. **Identical Model-Agnostic Harness + Multi-Track Metrics:** Every model receives the exact same neutral system prompt and 4 workspace tools (`run_command`, `read_file`, `write_file`, `list_files`) with workspace path confinement and zero cheat-sheet command recipes (enforced by automated pytest checks). The harness supports `--mode with-poe2|no-tools` (tool-lift ablation), `--timeout-scale` (Standard `1.0×` vs. Generous `2.0×` tracks), and `--trials k` (`pass^k` reliability + `Cond. Pass (No-TO)`).

## 3. Stuck-Mode & Failure Taxonomy

Every failing trial is automatically classified into a primary failure mode alongside granular trajectory signals:

| Failure Mode | Definition |
| :--- | :--- |
| `domain_logic_error` | Valid deliverable format and used `poe2`, but got PoE2 mechanics, constraints, or multi-step logic wrong |
| `cli_flag_confusion` | Multiple non-zero `poe2` exit codes due to invented or wrong CLI flags/arguments |
| `repeated_command_loop` | Repeated the exact same failing shell command 2+ times without adapting |
| `missing_deliverable` | Agent finished without creating one or more required output files |
| `invalid_json_or_schema` | Deliverable file exists on disk but fails JSON parsing |
| `engine_bypass_hallucination` | Agent never called `poe2` and guessed from pretrained memory |
| `max_turns_exhausted` | Exhausted the task's turn budget before finishing |
| `timeout` | Exceeded wall-clock timeout |
| `api_error` | Upstream model/gateway HTTP error |
