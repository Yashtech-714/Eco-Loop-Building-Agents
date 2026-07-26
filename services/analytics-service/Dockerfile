# =============================================================================
# Analytics Service — Dockerfile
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
COPY services/analytics-service/requirements.txt ./
RUN pip install -r requirements.txt

FROM dependencies AS development
COPY services/analytics-service/src/ ./src/
COPY services/analytics-service/config/ ./config/
USER appuser
EXPOSE 8003
HEALTHCHECK --interval=15s --timeout=5s --start-period=25s --retries=5 \
    CMD curl -sf http://localhost:8003/health || exit 1
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8003", "--reload"]

FROM dependencies AS production
COPY services/analytics-service/src/ ./src/
COPY services/analytics-service/config/ ./config/
RUN chown -R appuser:appgroup /app
USER appuser
EXPOSE 8003
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -sf http://localhost:8003/health || exit 1
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8003", "--workers", "2"]
