#!/usr/bin/env bash
# =============================================================================
# Automated PostgreSQL Backup Script
# =============================================================================
set -euo pipefail

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/postgres"

mkdir -p "${BACKUP_DIR}"

echo "[INFO] Starting PostgreSQL Backup at ${TIMESTAMP}..."

# Dump Simulation Database
pg_dump -h eco-loop-postgres-sim -U eco_sim -d eco_simulation -F c -b -v -f "${BACKUP_DIR}/sim_${TIMESTAMP}.dump"

# Dump Agent Database
pg_dump -h eco-loop-postgres-agent -U eco_agent -d eco_agent -F c -b -v -f "${BACKUP_DIR}/agent_${TIMESTAMP}.dump"

# Dump Analytics Database
pg_dump -h eco-loop-postgres-analytics -U eco_analytics -d eco_analytics -F c -b -v -f "${BACKUP_DIR}/analytics_${TIMESTAMP}.dump"

echo "[SUCCESS] Database dumps completed successfully at ${TIMESTAMP}."
