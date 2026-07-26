# Eco-Loop Platform — Automated Backup Strategy & Policy

## 1. Overview
This document outlines the backup, retention, and restore procedures for PostgreSQL databases, Redis stream state, and configuration secrets across production deployments.

---

## 2. Backup Retention Schedule

| Data Source | Frequency | Retention Period | Storage Target | Method |
|---|---|---|---|---|
| PostgreSQL (Sim) | Hourly (Differential), Daily (Full) | 30 Days | S3 Bucket (Encrypted) | `pg_dump` / WAL-G |
| PostgreSQL (Agent) | Daily (Full) | 30 Days | S3 Bucket (Encrypted) | `pg_dump` |
| PostgreSQL (Analytics) | Daily (Full) | 30 Days | S3 Bucket (Encrypted) | `pg_dump` |
| Redis Streams | Daily RDB Snapshot | 7 Days | Persistent Volume Claim | RDB Snapshots |
| Kubernetes Secrets | Daily Config Snapshot | 90 Days | Encrypted Vault / AWS KMS | Velero |

---

## 3. Restore Verification Workflow

1. Spin up isolated staging database instance.
2. Download target S3 backup dump file.
3. Execute `pg_restore` and verify database integrity.
4. Run platform integration smoke tests against restored database.
