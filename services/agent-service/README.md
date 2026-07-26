# Agent Service — Eco-Loop Platform

> **AI cognitive engine — LangGraph agent, LLM reasoning, planning, memory, tool calling, and optimization.**

---

## Responsibilities

| Responsibility | Status |
|---|---|
| LangGraph state graph for agent cognitive cycle | 🔄 Phase 5 |
| PydanticAI typed tool definitions and execution | 🔄 Phase 5 |
| LLM inference via Ollama (Qwen2.5-7B) | 🔄 Phase 5 |
| Planner — deterministic objective prioritization | 🔄 Phase 5 |
| Two-tier memory (short-term ring buffer + long-term DB) | 🔄 Phase 5 |
| Prompt construction from metrics + memory + objectives | 🔄 Phase 5 |
| Constraint validation before setpoint injection | 🔄 Phase 5 |
| Reasoning chain logging and explainability | 🔄 Phase 5 |
| Redis Streams consumer (sim.metrics.timestep) | 🔄 Phase 5 |
| REST call to Simulation Service to apply setpoints | 🔄 Phase 5 |
| Agent database persistence | 🔄 Phase 5 |

## Port

`8002` (internal network only)

## LangGraph Agent Graph Nodes

```
collect_context → plan → build_prompt → infer → execute_tools
    → validate → decide → reflect → actuate → [loop]
```

## Key Internal Modules (Phase 5)

```
src/
├── agent/
│   ├── core.py             # Agent orchestrator
│   ├── graph.py            # LangGraph state graph
│   ├── planner.py          # Deterministic objective prioritization
│   ├── memory.py           # Short + long term memory
│   ├── prompt_builder.py   # LLM prompt construction
│   ├── tool_executor.py    # PydanticAI tool dispatch
│   ├── reasoning_logger.py # Full chain capture
│   └── explainability.py   # Decision → plain English
├── tools/
│   ├── registry.py
│   ├── hvac_tools.py
│   ├── query_tools.py
│   └── analysis_tools.py
├── optimization/
│   ├── validator.py        # Hard constraint safety gate
│   ├── constraints.py      # YAML-based constraint evaluator
│   ├── comfort_model.py    # PMV/PPD Fanger model
│   └── energy_forecast.py
├── llm/
│   ├── client.py           # Ollama HTTP client
│   ├── models.py           # Model configuration registry
│   └── response_parser.py  # JSON extraction + fallback
├── consumer/
│   └── redis_consumer.py   # sim.metrics.timestep subscriber
├── publisher/
│   └── redis_publisher.py  # agent.decision.completed publisher
└── http_client/
    └── sim_client.py       # POST to Simulation Service
```

## Dependencies

- Ollama (LLM inference server — port 11434)
- PostgreSQL (Agent DB — port 5433)
- Redis (Event bus)
- Simulation Service (REST API for setpoint injection)
