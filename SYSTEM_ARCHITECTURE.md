# Eco-Loop — System Architecture Document
### Physical AI Building Energy Optimization Platform

> **Submission for:** Honeywell Building AI Hackathon
> **Category:** Physical AI Proof-of-Concept (PoC)
> **Stack:** Python 3.11 · FastAPI · LangGraph · Ollama (Qwen2.5-7B) · EnergyPlus · Redis Streams · PostgreSQL · React

---

## 1. Overview

Eco-Loop is a fully autonomous, closed-loop Physical AI platform that continuously optimizes building HVAC setpoints to minimize energy consumption while maintaining occupant thermal comfort within ASHRAE Standard 55 bounds.

The system ingests real-time sensor telemetry from an EnergyPlus digital twin, reasons over it using an LLM agent (Qwen2.5-7B via Ollama), and injects optimized control actions back into the simulation — creating a self-correcting feedback loop with measurable, quantifiable energy savings.

```
+---------------------------------------------------------------------------------+
|                         ECO-LOOP CLOSED-LOOP PIPELINE                          |
|                                                                                 |
|  +--------------+  telemetry  +--------------+  decision  +--------------+     |
|  | EnergyPlus   | ----------> |  LLM Agent   | ---------> |  Setpoint    |     |
|  | Digital Twin |             |  (Qwen2.5)   |            |  Injector    |     |
|  |              | <---------- |  setpoints   |            |              |     |
|  +--------------+             +--------------+            +--------------+     |
|         |                           |                            |             |
|    Redis Streams             LangGraph DAG                  REST API           |
|         |                           |                            |             |
|  +--------------+        +------------------+       +------------------+       |
|  | Analytics    |        | Reflection &     |       | HVAC Constraint  |       |
|  | Service      |        | Memory Engine    |       | Validator        |       |
|  +--------------+        +------------------+       +------------------+       |
|         |                                                                       |
|  +--------------+                                                               |
|  | Dashboard    | -- WebSocket --> Live KPI Streaming                           |
|  | (React)      |                                                               |
|  +--------------+                                                               |
+---------------------------------------------------------------------------------+
```

---

## 2. Microservice Architecture

The platform is composed of **five containerized microservices** orchestrated by Docker Compose.

| Service              | Port | Role                                                       |
|----------------------|------|------------------------------------------------------------|
| simulation-service   | 8001 | EnergyPlus digital twin runner, telemetry producer         |
| agent-service        | 8002 | LLM reasoning engine, decision maker, setpoint injector    |
| analytics-service    | 8003 | KPI computation, WebSocket broadcaster, Redis consumer     |
| gateway              | 8000 | API gateway, reverse proxy, CORS handler                   |
| dashboard            | 3000 | React + TypeScript live monitoring UI                      |

### Supporting Infrastructure

| Component  | Role                                                       |
|------------|------------------------------------------------------------|
| Redis 7    | Async event bus (Redis Streams), agent memory cache        |
| PostgreSQL | Persistent simulation run history, agent decisions         |
| Ollama     | Local LLM inference server (Qwen2.5-7B / Llama3.1)        |

---

## 3. Tool-Calling Architecture

### 3.1 Tool Registry Pattern

The agent uses a **dynamic tool registry** pattern. Tools are registered at startup and dispatched by name from LLM JSON output:

```python
registry.register_tool(
    name="ApplySetpointsTool",
    description="Apply cooling thermostat setpoints to EnergyPlus zones via REST API.",
    handler=_apply_setpoints,
)
registry.register_tool(
    name="ReadLiveMetricsTool",
    description="Read live building telemetry from Simulation Service.",
    handler=_read_live_metrics,
)
```

### 3.2 Tool Execution Flow

```
LLM JSON Output
      |
      v
LLMResponseParser.parse_json_response()
      |  extracts: proposed_setpoints, confidence_score, explanation
      v
DecisionValidator.validate_decision()
      |  checks: PMV bounds, max delta-setpoint <= 3 deg C, HVAC constraints
      v
apply_setpoints_handler()
      |  POST /setpoints --> Simulation Service REST API
      v
EnergyPlus Actuator Injection (via PyEnergyPlusWrapper)
```

### 3.3 Available Tools

| Tool Name                    | Endpoint                  | Purpose                                            |
|------------------------------|---------------------------|----------------------------------------------------|
| ApplySetpointsTool           | POST /setpoints           | Actuate cooling thermostat setpoints in EnergyPlus |
| ReadLiveMetricsTool          | GET /metrics/live         | Read current zone temperatures, PMV, power demand  |
| ReadSimulationStateTool      | GET /simulation/status    | Get current simulation run state and timestep      |
| ReadWeatherTool              | Embedded in telemetry     | Outdoor conditions (temp, RH, solar, wind)         |
| ReadHistoricalPerformanceTool| GET /analytics/trends     | Last N timesteps energy & comfort trend            |

### 3.4 MCP Protocol Alignment

The tool-calling framework is designed for **MCP (Model Context Protocol) compatibility**:
- Each tool exposes a typed JSON schema description (name, description, parameters)
- Tool responses follow a standardized `{"status": ..., "data": ...}` envelope
- The ToolRegistry can be swapped for an MCP ServerSession client without changing agent logic
- Tool definitions mirror Anthropic MCP tool format for forward compatibility

---

## 4. LangGraph Cognitive Cycle (Agent DAG)

The agent executes a **9-node deterministic DAG** on every simulation timestep:

```
analyze_state --> retrieve_context --> plan --> reason
                                                  |
                                         validate_decision
                                                  |
                                           execute_tools
                                                  |
                                              reflect
                                                  |
                                         publish_decision
                                                  |
                                          persist_memory
```

| Node              | Responsibility                                                          |
|-------------------|-------------------------------------------------------------------------|
| analyze_state     | Parse BuildingMetrics, identify comfort/energy violations               |
| retrieve_context  | Load last 3 memory entries from ShortTermMemory                         |
| plan              | Planner prioritizes objectives: MINIMIZE_ENERGY, MAINTAIN_COMFORT       |
| reason            | LLM inference - generates JSON decision with setpoints + explanation    |
| validate_decision | Safety gating: PMV bounds, rate-of-change limits, occupancy-awareness  |
| execute_tools     | Dispatches ApplySetpointsTool via REST to simulation service            |
| reflect           | ReflectionEngine scores decision quality (0-1.0), detects hallucinations|
| publish_decision  | Publishes agent.decision.completed event to Redis Streams               |
| persist_memory    | Adds timestep MemoryEntry to rolling 50-entry ShortTermMemory           |

---

## 5. Prompt Engineering Strategies

### 5.1 System Prompt Design

The system prompt is compact (~120 tokens) and encodes hard behavioral constraints:

```
You are an expert Physical AI Building Energy Optimization Agent.
Your objective is to optimize building HVAC operational setpoints to minimize
energy consumption while maintaining occupant thermal comfort.

RULES:
1. Always analyze building metrics, weather, and occupancy before proposing changes.
2. Maintain zone temperatures within acceptable comfort bounds (PMV between -0.5 and +0.5).
3. Do not change setpoints by more than 3.0 deg C per timestep.
4. Output your decision ONLY in valid JSON matching the requested JSON schema.
```

**Design rationale:**
- **Constraint-first ordering** — critical safety rules are numbered and placed at top before objectives
- **Schema enforcement** — explicit JSON output requirement reduces free-text hallucination
- **Role priming** — "Physical AI Expert" role increases domain specificity in model reasoning

### 5.2 User Prompt Structure (Structured Telemetry Injection)

Each user prompt is dynamically assembled with live telemetry:

```
CURRENT BUILDING STATUS:
Sim Time: 2026-07-25T14:30:00  |  Timestep: 58

OUTDOOR WEATHER:
Temp: 32.4 deg C | RH: 61.2% | Solar: 587.3 W/m2

ZONE TELEMETRY:
- Thermal Zone 1: Temp=23.8 deg C, Setpoint=24.0 deg C, PMV=0.21, Occupants=28, Mode=COOLING

ACTIVE OBJECTIVES:
- MINIMIZE_ENERGY
- MAINTAIN_COMFORT

MEMORY CONTEXT:
- T-56: Setpoint->23.5 deg C saved 420W, PMV=0.18 (comfort OK)
- T-57: High solar load, cooling demand +12%. Setpoint held at 23.5 deg C.
```

**Design rationale:**
- **Tabular zone format** keeps token count O(n_zones) not O(n_variables squared)
- **Memory context injection** allows LLM to reason over trends rather than single snapshots
- **Explicit objective ordering** signals priority weight to the model
- **Delta-based memory summaries** maximize information per token

### 5.3 JSON Schema Output Enforcement

```json
{
  "explanation": "<1-2 sentence human readable summary>",
  "confidence_score": <float between 0.0 and 1.0>,
  "proposed_setpoints": {
    "<zone_name>": <cooling_setpoint_c>
  },
  "fan_speed": <float 0.0-1.0 or null>
}
```

- Schema is injected directly into the prompt body
- LLMResponseParser.parse_json_response() uses regex extraction to handle markdown code fences
- Fallback default ({"Thermal Zone 1": 24.0}) is applied if JSON extraction fails

### 5.4 Token Budget Management

| Prompt Component            | Approximate Tokens |
|-----------------------------|--------------------|
| System prompt               | ~120               |
| Weather data                | ~30                |
| Zone telemetry (per zone)   | ~40                |
| Objectives                  | ~20                |
| Memory context (3 entries)  | ~90                |
| JSON schema                 | ~60                |
| **Total (4 zones)**         | **~480 tokens**    |

The 2048-token context window (num_ctx: 2048) comfortably accommodates prompts while leaving 1500+ tokens for model reasoning.

---

## 6. Prompt Latency Management

### 6.1 Latency Profile

| Component                                  | Typical Latency         |
|--------------------------------------------|-------------------------|
| EnergyPlus timestep advance                | < 1 ms (mock)           |
| Ollama LLM inference (Qwen2.5-7B, GPU)     | 800 ms - 2,500 ms       |
| Ollama LLM inference (CPU-only)            | 8,000 ms - 30,000 ms    |
| Redis stream publish                       | < 5 ms                  |
| Analytics computation                      | < 20 ms                 |
| Dashboard WebSocket broadcast              | < 10 ms                 |

### 6.2 Latency Mitigation Strategies

**Strategy 1 — Async Non-Blocking Architecture**
All services are built on FastAPI + asyncio. LLM inference never blocks the simulation timestep loop.

**Strategy 2 — Configurable Timestep Stride**
The background loop advances one 15-minute simulation timestep every 5 real seconds. The agent is triggered every N timesteps (configurable via AGENT_DECISION_INTERVAL env var).

**Strategy 3 — LLM Timeout + Fallback**
```python
timeout_seconds: float = 60.0  # Ollama client timeout
# On timeout: agent applies "hold current setpoints" fallback
```

**Strategy 4 — Prompt Compression**
- Zone telemetry uses compact table format (not verbose JSON)
- Memory entries summarized to 1 line per entry
- System prompt tokens amortized (reused across all timesteps)

**Strategy 5 — Model Selection Flexibility**
Ollama model is configurable via OLLAMA_MODEL env var. Switch from qwen2.5:7b to qwen2.5:3b for lower latency deployments with minimal prompt changes.

---

## 7. Handling Lengthy Simulation Logs

### 7.1 Ring Buffer for Live Metrics

The simulation service maintains a **fixed-size ring buffer** (default 100 entries):

```python
ring_buffer = MetricsRingBuffer(capacity=100)
ring_buffer.append(metrics)  # evicts oldest on overflow
```

This bounds memory usage to O(100 * ~2KB) = ~200KB regardless of simulation duration.

### 7.2 Structured JSON Logging

All services use structlog with:
- **Correlation IDs** per request for distributed tracing
- **Log level filtering** — info and above in production; debug in development
- **Field-level indexing** — simulation_id, timestep, service always present

```json
{
  "simulation_id": "a8b5ff18-...",
  "timestep": 780,
  "total_power_w": 36240.94,
  "avg_temp": 19.14,
  "event": "metrics_collected",
  "level": "debug"
}
```

### 7.3 Agent Memory Truncation

The ShortTermMemory uses a rolling window of **50 entries maximum**:
```python
capacity: int = 50       # max stored timesteps
summary_window: int = 3  # entries injected into prompts
```

### 7.4 Database Pagination

All REST APIs returning historical data support cursor-based pagination:
```
GET /analytics/trends?limit=50&cursor=<timestep>
GET /runs?limit=20&page=2
```

### 7.5 Redis Stream Retention Policy

Redis streams use `MAXLEN ~10000` to retain the last 10,000 events (~20-50 MB).

---

## 8. Event Communication Schema (CloudEvents 1.0)

All inter-service events follow the CloudEvents 1.0 specification:

```json
{
  "id": "uuid",
  "source": "simulation-service",
  "type": "sim.metrics.timestep",
  "specversion": "1.0",
  "time": "2026-07-26T10:00:00Z",
  "simulation_id": "uuid",
  "sequence": 42,
  "data": { "BuildingMetrics payload" }
}
```

| Stream Topic                | Producer            | Consumer                        | Payload           |
|-----------------------------|---------------------|---------------------------------|-------------------|
| sim.metrics.timestep        | simulation-service  | analytics-service, agent-service| BuildingMetrics   |
| sim.setpoints.applied       | simulation-service  | analytics-service               | SetpointsApplied  |
| agent.decision.completed    | agent-service       | analytics-service               | AgentDecision     |

---

## 9. Security & Reliability

| Concern             | Implementation                                                         |
|---------------------|------------------------------------------------------------------------|
| API Authentication  | JWT Bearer token auth on all gateway-exposed endpoints                 |
| Input Validation    | Pydantic v2 models enforce all contract types at service boundaries    |
| HVAC Safety Gate    | HVACConstraintValidator blocks out-of-bound setpoints before actuation |
| Rate Limiting       | Nginx gateway enforces per-IP request limits                           |
| Non-root Containers | All Docker containers run as UID 1001 (appuser)                        |
| Secret Management   | All credentials via environment variables; .env.example provided       |
| Health Checks       | All services expose GET /health liveness + readiness probes            |
| Circuit Breaker     | ResilientHttpClient wraps all inter-service HTTP calls with retry      |

---

## 10. Observability Stack

| Signal   | Tool              | Endpoint                   |
|----------|-------------------|----------------------------|
| Metrics  | Prometheus        | GET /{service}/metrics     |
| Traces   | OpenTelemetry     | Jaeger / Grafana Tempo     |
| Logs     | structlog JSON    | Docker log aggregation     |
| Dashboard| Grafana           | http://localhost:3001      |
| Alerts   | AlertManager      | serviceDown, highEnergy    |

---

## 11. Deployment Targets

```
Local Development:     docker compose up -d
Kubernetes (Minikube): helm install eco-loop ./deployment/helm/eco-loop-platform
Production Cloud:      Any CNCF-compliant K8s cluster (EKS, GKE, AKS)
```

---

*Document Version: 1.0 | Platform Version: 0.1.0 | Date: 2026-07-26*
