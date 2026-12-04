# Contributing to PoE-Bench

We welcome both **new model leaderboard submissions** and **new Path of Exile 2 execution tasks**!

## 1. Submitting a Model Evaluation to the Leaderboard

1. Install `poe2brain` (`>=0.2.6`) and `poe-bench` (or use `ghcr.io/lifan-builds/poe-bench:latest`).
2. Run the standard v1.1.0 hard-core suite (or all 22 tasks) against any OpenAI-compatible endpoint:
   ```bash
   export OPENAI_BASE_URL="https://api.openai.com/v1"   # or OpenRouter / Gemini OpenAI-compat / LiteLLM
   export OPENAI_API_KEY="sk-..."
   uv run poe-bench run -m <your-model-id> --workers 4 --out results/raw_<model>.json
   ```
   For maximum isolation (recommended for official submissions), run with `--backend docker`:
   ```bash
   docker build -t poe-bench:latest .
   uv run poe-bench run --backend docker -m <your-model-id> --out results/raw_<model>.json
   ```
3. Scrub local machine paths and gateway URLs before opening a PR:
   ```bash
   uv run poe-bench scrub results/raw_<model>.json --drop-events --out results/submissions/<model>.json
   ```
4. Open a PR including:
   - Your scrubbed `results/submissions/<model>.json`
   - Exact provider + model ID + reasoning effort setting
   - Date run and `poe2brain` version (`poe2 --version`)

## 2. Adding a New Benchmark Task

Every task lives under `tasks/<NN-slug>/` and MUST satisfy all five PoE-Bench invariants:
1. **100% Offline & Deterministic:** Stage all XML builds, trade snapshots, filters, or clipboard items inside `workspace/`. Zero live network fetches or `POESESSID`.
2. **Zero-Spoiler Prompt:** `instruction.md` must NEVER spoon-feed literal `poe2 <subcmd>` recipes or ` --flag` spoilers (enforced automatically by `tests/test_harness.py`).
3. **Engine-Verified Grading:** `tests/test_outputs.py` must verify workspace artifacts via real `poe2brain` engines (`BuildService`, `FilterValidator`, `ModPoolEngine`, `WaystoneRegexEngine`)—never brittle prose regex matching.
4. **100% Oracle Verification:** `solution/solve.sh` must pass `uv run poe-bench oracle -t <NN-slug>` cleanly with no temporary file collisions (`mktemp -d`).
5. **Clean Lint & Unit Tests:** `uv run ruff check .` and `uv run pytest -v tests/test_harness.py` must pass.
