# Isolated execution environment for PoE-Bench (Terminal-Bench / Harbor compatible)
FROM python:3.12-slim

LABEL org.opencontainers.image.source="https://github.com/lifan-builds/poe-bench"
LABEL org.opencontainers.image.description="PoE-Bench: Offline, game-engine-verified AI agent benchmark for Path of Exile 2 (PoE2)"
LABEL org.opencontainers.image.licenses="GPL-3.0-only"

RUN apt-get update && apt-get install -y --no-install-recommends \
    bash build-essential ca-certificates curl git jq unzip zlib1g zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8
ENV POE2BRAIN_NO_UPDATE_CHECK=1
ENV POE2BRAIN_NO_AUTO_UPDATE=1
ENV POE2BRAIN_POB2_DIR=/root/.cache/poe2brain/pob2
ENV POE2BRAIN_PRICE_SNAPSHOT=/opt/poe-bench/poe_bench/data/price_snapshot.json
ENV POE_BENCH_POE2_BIN=/opt/poe2-venv/bin/poe2
ENV POE_BENCH_TASKS_DIR=/opt/poe-bench/tasks

# Install uv + poe2brain into an isolated venv (/opt/poe2-venv) and symlink poe2 to /usr/local/bin
RUN pip install --no-cache-dir uv \
    && uv venv /opt/poe2-venv --python 3.12 \
    && uv pip install --python /opt/poe2-venv/bin/python --no-cache "poe2brain>=0.4.0" pytest \
    && ln -sf /opt/poe2-venv/bin/poe2 /usr/local/bin/poe2

# Install poe-bench CLI in editable mode from /opt/poe-bench
COPY pyproject.toml README.md LICENSE /opt/poe-bench/
COPY poe_bench /opt/poe-bench/poe_bench
COPY tasks /opt/poe-bench/tasks
RUN uv pip install --system --no-cache -e /opt/poe-bench

# Pre-bootstrap headless LuaJIT + PathOfBuilding-PoE2 runtime at image build time for 100% offline --network none execution
RUN poe2 bootstrap pob2

WORKDIR /workspace
CMD ["bash"]
