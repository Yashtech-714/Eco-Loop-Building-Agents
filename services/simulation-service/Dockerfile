# =============================================================================
# Simulation Service — Dockerfile
# =============================================================================
# Multi-stage build. The production stage installs EnergyPlus binaries.
# =============================================================================

# ---------------------------------------------------------------------------
# Stage 1: Base Python
# ---------------------------------------------------------------------------
FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONFAULTHANDLER=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONPATH=/app

# EnergyPlus configuration
ARG ENERGYPLUS_VERSION=23.2.0
ARG ENERGYPLUS_SHA=ca3f785
ARG ENERGYPLUS_DIR=/usr/local/EnergyPlus-${ENERGYPLUS_VERSION}

ENV ENERGYPLUS_DIR=${ENERGYPLUS_DIR}

RUN groupadd --gid 1001 appgroup && \
    useradd --uid 1001 --gid appgroup --no-create-home --shell /bin/bash appuser

# OS dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    wget \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# ---------------------------------------------------------------------------
# Stage 2: EnergyPlus installer
# ---------------------------------------------------------------------------
FROM base AS energyplus-installer

ARG ENERGYPLUS_VERSION=23.2.0
ARG ENERGYPLUS_SHA=ca3f785

# Download and install EnergyPlus
# NOTE: Adjust the download URL for the target platform
RUN wget -q \
    "https://github.com/NREL/EnergyPlus/releases/download/v${ENERGYPLUS_VERSION}/EnergyPlus-${ENERGYPLUS_VERSION}-${ENERGYPLUS_SHA}-Linux-Ubuntu22.04-x86_64.sh" \
    -O /tmp/energyplus_installer.sh && \
    chmod +x /tmp/energyplus_installer.sh && \
    /tmp/energyplus_installer.sh --prefix=/usr/local --skip-license && \
    rm /tmp/energyplus_installer.sh

# ---------------------------------------------------------------------------
# Stage 3: Python Dependencies
# ---------------------------------------------------------------------------
FROM base AS dependencies

COPY shared/ /app/shared/
RUN pip install -e /app/shared/

COPY services/simulation-service/requirements.txt ./
RUN pip install -r requirements.txt

# ---------------------------------------------------------------------------
# Stage 4: Development
# ---------------------------------------------------------------------------
FROM dependencies AS development

COPY services/simulation-service/src/ ./src/
COPY services/simulation-service/config/ ./config/
COPY services/simulation-service/idf/ ./idf/

USER appuser
EXPOSE 8001

HEALTHCHECK --interval=15s --timeout=5s --start-period=30s --retries=5 \
    CMD curl -sf http://localhost:8001/health || exit 1

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8001", "--reload"]

# ---------------------------------------------------------------------------
# Stage 5: Production (with EnergyPlus)
# ---------------------------------------------------------------------------
FROM dependencies AS production

# Copy EnergyPlus from installer stage
COPY --from=energyplus-installer /usr/local/EnergyPlus-23.2.0 /usr/local/EnergyPlus-23.2.0

COPY services/simulation-service/src/ ./src/
COPY services/simulation-service/config/ ./config/
COPY services/simulation-service/idf/ ./idf/

RUN chown -R appuser:appgroup /app

USER appuser
EXPOSE 8001

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -sf http://localhost:8001/health || exit 1

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8001"]
