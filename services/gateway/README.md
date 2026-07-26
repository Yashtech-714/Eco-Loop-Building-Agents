# API Gateway — Eco-Loop Platform

> **External interface, request routing, API aggregation, and health monitoring for the Eco-Loop Platform.**

---

## Responsibilities

| Responsibility | Status |
|---|---|
| Route external API requests to downstream services | 🔄 Phase 3 |
| Aggregate health from all services | 🔄 Phase 3 |
| WebSocket proxy to Analytics Service | 🔄 Phase 3 |
| Request ID injection and CORS handling | 🔄 Phase 3 |
| Rate limiting (future) | ⏳ Planned |
| JWT authentication (future) | ⏳ Planned |
| OpenAPI documentation aggregation | 🔄 Phase 3 |

## Port

`8000` (external-facing)

## Upstream Services

| Service | Internal URL | Routes |
|---|---|---|
| Simulation Service | `http://simulation-service:8001` | `/api/v1/sim/**` |
| Agent Service | `http://agent-service:8002` | `/api/v1/agent/**` |
| Analytics Service | `http://analytics-service:8003` | `/api/v1/analytics/**`, `/ws/**` |

## Configuration

See `config/settings.py` and `.env.example` for all environment variables.

## Running Locally

```bash
# In Docker
docker compose up gateway

# Direct (requires virtual environment)
cd services/gateway
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Aggregated platform health |
| `GET` | `/docs` | OpenAPI documentation |
| `*` | `/api/v1/sim/**` | Proxied to Simulation Service |
| `*` | `/api/v1/agent/**` | Proxied to Agent Service |
| `*` | `/api/v1/analytics/**` | Proxied to Analytics Service |
| `WS` | `/ws/live` | WebSocket proxy to Analytics |

## Testing

```bash
pytest tests/ -v
```

## Future Implementation

- Implement `httpx.AsyncClient` proxy to each downstream service
- Add `X-Request-ID` middleware
- Add rate limiting via `slowapi`
- Add JWT auth via `python-jose`
- Implement response caching for expensive analytics queries
