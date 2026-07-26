# API Reference

All external API interactions go through the API Gateway at `http://localhost:8000`.

## Interactive Docs

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Gateway Endpoints

- `GET /health` — Platform aggregated health check
- `POST /api/v1/sim/start` — Start a new simulation run
- `POST /api/v1/sim/stop` — Stop simulation
- `GET /api/v1/metrics/live` — Live building metrics
- `GET /api/v1/agent/decisions` — Agent decision audit history
- `GET /api/v1/analytics/kpis` — Energy & comfort KPIs
