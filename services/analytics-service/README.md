# Analytics Service — Eco-Loop Platform

> **KPI calculation engine, comfort analytics, carbon accounting, historical report generation, and WebSocket telemetry stream.**

---

## Responsibilities

| Responsibility | Status |
|---|---|
| Real-time energy KPI calculation (kWh, kW peak, demand curves) | 🔄 Phase 6 |
| PMV & PPD comfort aggregation & comfort hours metrics | 🔄 Phase 6 |
| Carbon emissions & avoided carbon calculations | 🔄 Phase 6 |
| Structured simulation summary report generation | 🔄 Phase 6 |
| Redis Streams subscriber (all simulation + agent streams) | 🔄 Phase 6 |
| Analytics database persistence & time-series cache | 🔄 Phase 6 |
| WebSocket live KPI broadcast to Dashboard | 🔄 Phase 6 |

## Port

`8003` (internal network only)

## Redis Event Subscriptions

- `sim.metrics.timestep`
- `agent.decision.completed`
- `sim.setpoints.applied`

## Key Internal Modules (Phase 6)

```
src/
├── engine/
│   ├── kpi_engine.py          # Energy KPI calculations
│   ├── comfort_calculator.py  # PMV aggregation & comfort hours
│   ├── carbon_calculator.py   # Carbon intensity calculations
│   └── report_builder.py      # Summary report builder
├── consumer/
│   └── redis_consumer.py      # Multi-stream subscriber
├── publisher/
│   └── redis_publisher.py     # analytics.kpi.updated publisher
├── websocket/
│   └── ws_manager.py          # Dashboard WebSocket connection manager
├── database/
│   ├── engine.py
│   ├── models.py
│   └── repositories/
└── routers/
    ├── kpis.py
    ├── timeseries.py
    ├── comparison.py
    ├── reports.py
    └── health.py
```
