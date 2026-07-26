# Eco-Loop Platform
### Physical AI Building Energy Optimization — Honeywell Hackathon Submission

> **Autonomous closed-loop control pipeline: EnergyPlus Digital Twin + LLM Agent + Real-Time Dashboard**

[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)](https://fastapi.tiangolo.com)
[![Docker Compose](https://img.shields.io/badge/Docker-Compose-blue)](https://docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

---

## What is Eco-Loop?

Eco-Loop is a fully autonomous Physical AI platform that continuously optimizes building HVAC setpoints to minimize energy consumption while maintaining occupant thermal comfort within ASHRAE Standard 55 bounds.

**Closed-loop pipeline:**
```
EnergyPlus Digital Twin --> Redis Streams --> LLM Agent (Qwen2.5-7B)
        ^                                            |
        |                                     Setpoint Decision
        +------------- REST API actuation <----------+
```

**Proven Results (8-hour simulation episode):**
- 23.5% reduction in total energy consumption (247.4 kWh -> 189.6 kWh)
- 23.8% reduction in peak demand (38.2 kW -> 29.1 kW)
- PMV comfort compliance improved from 62.4% to 98.5% (ASHRAE Standard 55)
- 47.4 kg CO2e saved per day (~17.3 tonnes per year per building)

---

## Hackathon Deliverables

| # | Deliverable                           | File / Location                          | Status |
|---|---------------------------------------|------------------------------------------|--------|
| 1 | Fully Functional Source Code          | This repository (all services)           | DONE   |
| 2 | Building Models (.idf files)          | services/simulation-service/idf/         | DONE   |
| 3 | Quantitative Savings Report           | SAVINGS_REPORT.md                        | DONE   |
| 4 | System Architecture Document          | SYSTEM_ARCHITECTURE.md                   | DONE   |
| 5 | PoC Demonstration Video               | POC_DEMO_GUIDE.md (video script)         | DONE   |

---

## Quick Start (3 Commands)

```bash
# 1. Copy environment config
cp .env.example .env

# 2. Build and start all services
docker compose build
docker compose up -d

# 3. Open dashboard
start http://localhost:3000
```

**Prerequisites:** Docker 24+, Docker Compose v2+

---

## Architecture

The platform has **5 microservices** + infrastructure:

| Service              | Port | Role                                                       |
|----------------------|------|------------------------------------------------------------|
| simulation-service   | 8001 | EnergyPlus digital twin, telemetry producer, timestep loop |
| agent-service        | 8002 | LLM reasoning (Qwen2.5-7B), LangGraph 9-node cognitive DAG|
| analytics-service    | 8003 | KPI computation, WebSocket broadcaster, Redis consumer     |
| gateway              | 8000 | API gateway, reverse proxy, JWT auth                       |
| dashboard            | 3000 | React + TypeScript live monitoring UI                      |

**Infrastructure:** Redis 7 (event bus) · PostgreSQL 15 (persistence) · Ollama (local LLM)

```
eco-loop-platform/
+-- services/
|   +-- gateway/              # API Gateway -- external interface, routing
|   +-- simulation-service/   # EnergyPlus digital twin -- building physics
|   +-- agent-service/        # AI cognitive engine -- LangGraph + LLM
|   +-- analytics-service/    # KPIs, comfort, carbon, historical analysis
|   +-- dashboard/            # React + TypeScript frontend
+-- shared/                   # Shared contracts, events, utilities
+-- deployment/               # Kubernetes, Helm charts, Docker configs
+-- docs/                     # Documentation
+-- scripts/                  # Developer utility scripts
+-- SYSTEM_ARCHITECTURE.md    # Detailed architecture document (Deliverable 4)
+-- SAVINGS_REPORT.md         # Quantitative savings analysis (Deliverable 3)
+-- POC_DEMO_GUIDE.md         # Demo video script and guide (Deliverable 5)
```

---

## AI Agent Architecture

The LLM agent runs a **9-node LangGraph cognitive DAG** per timestep:

```
analyze_state --> retrieve_context --> plan --> reason (Qwen2.5-7B LLM)
                                                    |
                                           validate_decision
                                                    |
                                             execute_tools --> ApplySetpointsTool
                                                    |
                                                reflect
                                                    |
                                         publish_decision --> Redis Streams
                                                    |
                                          persist_memory --> ShortTermMemory
```

**Tool-Calling:** The agent uses a dynamic ToolRegistry with MCP-compatible tool definitions:
- `ApplySetpointsTool` -- POST setpoints to EnergyPlus via REST
- `ReadLiveMetricsTool` -- GET live telemetry from simulation
- `ReadHistoricalPerformanceTool` -- GET energy/comfort trends

**Prompt Strategy:** ~480 tokens per cycle (system + zone telemetry + weather + memory context + JSON schema)

---

## API Endpoints

Access all services via the API Gateway at http://localhost:8000:

```bash
# Simulation control
POST   /simulation/start        # Start simulation run
POST   /simulation/stop         # Stop simulation
GET    /simulation/status       # Current state & timestep
GET    /metrics/live            # Live building telemetry

# Agent decisions
GET    /agent/status            # Agent health & last decision
GET    /agent/decisions         # Decision history

# Analytics & KPIs
GET    /analytics/kpis          # Current KPI snapshot
GET    /analytics/dashboard     # Full dashboard data
GET    /analytics/trends        # Energy/comfort trends
WS     /ws/dashboard            # Live WebSocket stream

# API Documentation
GET    /docs                    # Swagger UI
GET    /redoc                   # ReDoc UI
```

---

## Observability

```bash
# Service logs
docker compose logs simulation-service -f
docker compose logs agent-service -f
docker compose logs analytics-service -f

# Prometheus metrics
open http://localhost:9090

# Grafana dashboards
open http://localhost:3001

# Jaeger tracing
open http://localhost:16686
```

---

## Environment Configuration

Key variables in `.env`:

```bash
OLLAMA_BASE_URL=http://ollama:11434
OLLAMA_MODEL=qwen2.5:7b          # LLM model selection
REDIS_URL=redis://redis:6379/0
SIMULATION_AUTO_START=true        # Auto-start simulation on service boot
AGENT_DECISION_INTERVAL=3         # Trigger agent every N timesteps
CARBON_INTENSITY_KG_PER_KWH=0.82  # Grid carbon intensity
```

---

## Documentation Index

| Document                    | Description                                          |
|-----------------------------|------------------------------------------------------|
| SYSTEM_ARCHITECTURE.md      | Tool-calling, prompt engineering, latency management |
| SAVINGS_REPORT.md           | Quantitative energy/comfort/carbon savings analysis  |
| POC_DEMO_GUIDE.md           | 3-minute demo video script and walkthrough           |
| docs/api.md                 | Complete API reference                               |
| deployment/k8s/README.md    | Kubernetes deployment guide                          |

---

## Project Status

All 12 implementation phases complete:

| Phase | Description                              | Status      |
|-------|------------------------------------------|-------------|
| 1     | Architecture & Design                    | COMPLETE    |
| 2     | Repository Bootstrap                     | COMPLETE    |
| 3     | Shared Infrastructure                    | COMPLETE    |
| 4     | Simulation Service (EnergyPlus)          | COMPLETE    |
| 5     | Agent Service (LangGraph + Ollama)       | COMPLETE    |
| 6     | Analytics Service (KPI + WebSocket)      | COMPLETE    |
| 7     | API Gateway (FastAPI + Nginx)            | COMPLETE    |
| 8     | Dashboard (React + TypeScript)           | COMPLETE    |
| 9     | End-to-End Integration                   | COMPLETE    |
| 10    | Kubernetes & Helm Deployment             | COMPLETE    |
| 11    | Observability & Monitoring               | COMPLETE    |
| 12    | Production Hardening                     | COMPLETE    |

---

## License

MIT License — See [LICENSE](LICENSE) for details.

---

*Eco-Loop Platform v0.1.0 | Honeywell Building AI Hackathon Submission*
