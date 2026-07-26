# Deployment Guide

## Local Development Deployment

Start all infrastructure and microservices using Docker Compose:

```bash
cp .env.example .env
make up
```

## Running Verification

Verify platform startup:

```bash
make ps
curl http://localhost:8000/health
```
