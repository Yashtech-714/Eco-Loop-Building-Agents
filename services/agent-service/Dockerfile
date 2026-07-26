# =============================================================================
# Agent Service — Dockerfile
# =============================================================================

FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONFAULTHANDLER=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app

RUN groupadd --gid 1001 appgroup && \
    useradd --uid 1001 --gid appgroup --no-create-home appuser

RUN apt-get update && apt-get install -y --no-install-recommends curl && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

FROM base AS dependencies
COPY shared/ /app/shared/
RUN pip install -e /app/shared/
COPY services/agent-service/requirements.txt ./
RUN pip install -r requirements.txt

FROM dependencies AS development
COPY services/agent-service/src/ ./src/
COPY services/agent-service/config/ ./config/
USER appuser
EXPOSE 8002
HEALTHCHECK --interval=15s --timeout=5s --start-period=45s --retries=5 \
    CMD curl -sf http://localhost:8002/health || exit 1
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8002", "--reload"]

FROM dependencies AS production
COPY services/agent-service/src/ ./src/
COPY services/agent-service/config/ ./config/
RUN chown -R appuser:appgroup /app
USER appuser
EXPOSE 8002
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -sf http://localhost:8002/health || exit 1
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8002"]
