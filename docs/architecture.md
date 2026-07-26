# Platform Architecture

## Cloud-Native Microservices Topology

The platform consists of 5 independently deployable services:

1. **API Gateway** (`:8000`): External routing, API aggregation, health monitoring.
2. **Simulation Service** (`:8001`): EnergyPlus digital twin, runtime API callbacks, setpoint injection.
3. **Agent Service** (`:8002`): LangGraph state graph, LLM client, planner, memory, validator.
4. **Analytics Service** (`:8003`): Energy KPIs, comfort analytics, carbon accounting, reports.
5. **Dashboard** (`:3000`): React + Vite frontend visualization.

## Inter-Service Communication

- **Asynchronous Events**: Redis Streams for metric notifications and decision events.
- **Synchronous REST**: Agent Service calls Simulation Service `POST /internal/setpoints` for setpoint actuation.
