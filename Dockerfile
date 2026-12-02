# Isolated execution environment for PoE-Bench (Terminal-Bench / Harbor compatible)
FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    bash ca-certificates curl git jq \
    && rm -rf /var/lib/apt/lists/*

# Install uv + poe2brain into /opt/poe2 (isolated from /workspace)
RUN pip install --no-cache-dir uv \
    && uv tool install --python 3.12 poe2brain

ENV PATH="/root/.local/bin:${PATH}"
ENV POE2BRAIN_DISABLE_UPDATE_CHECK=1

# Pre-bootstrap headless LuaJIT + PathOfBuilding-PoE2 runtime at image build time
RUN poe2 doctor --json || true

WORKDIR /workspace
CMD ["bash"]
