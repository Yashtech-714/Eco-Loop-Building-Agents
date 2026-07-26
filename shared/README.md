# Shared Library — eco-loop-shared

> **Cross-cutting contracts, events, utilities, and infrastructure for all Eco-Loop Platform services.**

---

## Purpose

The shared library is the **single source of truth** for:
- API contracts (Pydantic models that cross service boundaries)
- Event schemas (Redis Streams payloads)
- Shared configuration patterns
- Structured logging factory
- Common exceptions
- Stateless utility functions

## Critical Rule

> **This library contains NO business logic.**
>
> Business logic belongs inside individual service implementations.
> Shared packages contain only: data shapes, contracts, utilities, and infrastructure configuration.

## Packages

| Package | Purpose |
|---|---|
| `contracts/` | Pydantic models representing shared API and data contracts |
| `events/` | Redis Streams event schemas, topic constants, CloudEvents envelope |
| `config/` | Base Pydantic Settings for service configuration |
| `logging/` | Structured JSON logger factory (structlog) |
| `exceptions/` | Platform-wide exception hierarchy |
| `models/` | Re-exported model aliases for convenience |
| `utils/` | Stateless utility functions (time, units, IDs) |

## Installation

Each Python service installs this package as a local editable dependency:

```toml
# In each service's pyproject.toml:
[project.dependencies]
eco-loop-shared = {path = "../../shared", editable = true}
```

Or via pip in development:

```bash
pip install -e ../../shared
```

## Usage

```python
from contracts.metrics import BuildingMetrics
from contracts.agent import AgentDecision
from events.schemas import MetricsTimestepEvent
from events.topics import STREAM_SIM_METRICS_TIMESTEP
from logging import get_logger

logger = get_logger("simulation-service")
```

## Adding New Contracts

1. Add the Pydantic model to the appropriate module in `contracts/`
2. Export it from `contracts/__init__.py`
3. Update this README
4. All services will automatically see the change (editable install)

> ⚠️ **Breaking changes** to contracts must be versioned. Introduce a new model class (e.g., `BuildingMetricsV2`) rather than modifying existing ones.
