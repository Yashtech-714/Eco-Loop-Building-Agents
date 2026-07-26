# Simulation Service — Eco-Loop Platform

> **EnergyPlus digital twin management — building physics, runtime API, simulation lifecycle, and setpoint injection.**

---

## Responsibilities

| Responsibility | Status |
|---|---|
| EnergyPlus process lifecycle (start, stop, pause, resume) | 🔄 Phase 4 |
| pyenergyplus runtime API — read variables, write actuators | 🔄 Phase 4 |
| Per-timestep metrics collection and normalization | 🔄 Phase 4 |
| Publish `sim.metrics.timestep` events to Redis Streams | 🔄 Phase 4 |
| Receive and apply control actions from Agent Service | 🔄 Phase 4 |
| Baseline (unoptimized) simulation runner | 🔄 Phase 4 |
| IDF file management via eppy | 🔄 Phase 4 |
| Simulation database persistence | 🔄 Phase 4 |

## Port

`8001` (internal network only — not accessible externally)

## Dependencies

- EnergyPlus 23.x (installed in Docker image)
- pyenergyplus (Python runtime API bindings)
- eppy (IDF file manipulation)
- PostgreSQL (Simulation DB — port 5432)
- Redis (Event bus)

## Key Internal Modules (Phase 4)

```
src/
├── engine/
│   ├── engine.py           # EnergyPlus process lifecycle
│   ├── wrapper.py          # pyenergyplus API surface
│   ├── metrics_collector.py # Normalize raw EP outputs → BuildingMetrics
│   ├── setpoint_injector.py # Write control actions to EnergyPlus
│   ├── baseline_runner.py   # Rule-based unoptimized simulation
│   └── idf_manager.py       # IDF file read/modify via eppy
├── publisher/
│   └── redis_publisher.py   # Publish to Redis Streams
├── database/
│   ├── engine.py
│   ├── models.py
│   └── repositories/
├── state/
│   ├── simulation_state.py  # In-memory SimulationState singleton
│   └── ring_buffer.py       # Rolling metrics window
└── routers/
    ├── lifecycle.py         # POST /start, /stop, /pause, /resume
    ├── metrics.py           # GET /metrics/live, /metrics/history
    ├── setpoints.py         # POST /internal/setpoints
    └── health.py
```

## Configuration

See `config/settings.py` for all environment variables.

## Running Locally

```bash
docker compose up simulation-service
```

> ⚠️ EnergyPlus must be installed inside the Docker image. The Dockerfile handles this automatically.

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/sim/start` | Start a new simulation run |
| `POST` | `/sim/stop` | Stop the running simulation |
| `POST` | `/sim/pause` | Pause the control loop |
| `POST` | `/sim/resume` | Resume simulation |
| `GET` | `/sim/status` | Current SimulationState |
| `GET` | `/metrics/live` | Current BuildingMetrics snapshot |
| `GET` | `/metrics/history` | Historical metrics |
| `POST` | `/internal/setpoints` | Receive ControlAction from Agent |
| `GET` | `/health` | Service health |
