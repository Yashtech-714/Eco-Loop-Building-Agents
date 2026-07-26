# =============================================================================
# API Gateway — Dockerfile
# =============================================================================
# Multi-stage build with separate development and production targets.
# =============================================================================

# ---------------------------------------------------------------------------
# Stage 1: Base — shared Python setup
# ---------------------------------------------------------------------------
FROM python:3.11-slim AS base

# Build arguments
ARG SERVICE_NAME=gateway
ARG SERVICE_PORT=8000

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONFAULTHANDLER=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONPATH=/app \
    SERVICE_NAME=${SERVICE_NAME} \
    SERVICE_PORT=${SERVICE_PORT}

# Create non-root user for security
RUN groupadd --gid 1001 appgroup && \
    useradd --uid 1001 --gid appgroup --no-create-home --shell /bin/bash appuser

# Install OS-level dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# ---------------------------------------------------------------------------
# Stage 2: Dependencies — install Python packages
# ---------------------------------------------------------------------------
FROM base AS dependencies

# Copy and install shared library first (cached layer)
COPY shared/ /app/shared/
RUN pip install -e /app/shared/

# Copy service requirements and install
COPY services/gateway/requirements.txt ./
RUN pip install -r requirements.txt

# ---------------------------------------------------------------------------
# Stage 3: Development — hot reload enabled
# ---------------------------------------------------------------------------
FROM dependencies AS development

# Copy service source
COPY services/gateway/src/ ./src/
COPY services/gateway/config/ ./config/

# Install dev dependencies
COPY services/gateway/requirements.txt ./
RUN pip install watchfiles

USER appuser
EXPOSE ${SERVICE_PORT}

HEALTHCHECK --interval=15s --timeout=5s --start-period=20s --retries=5 \
    CMD curl -sf http://localhost:${SERVICE_PORT}/health || exit 1

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# ---------------------------------------------------------------------------
# Stage 4: Production — optimized, no dev tools
# ---------------------------------------------------------------------------
FROM dependencies AS production

# Copy service source
COPY services/gateway/src/ ./src/
COPY services/gateway/config/ ./config/

# Set proper ownership
RUN chown -R appuser:appgroup /app

USER appuser
EXPOSE ${SERVICE_PORT}

HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -sf http://localhost:${SERVICE_PORT}/health || exit 1

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
