# Dashboard Service — Eco-Loop Platform

> **React + Vite + TypeScript Frontend Dashboard for real-time Physical AI observability, building telemetry, agent reasoning visualization, and AI vs. Baseline analytics.**

---

## Responsibilities

| Responsibility | Status |
|---|---|
| Overview / Command Center (KPI Cards, Live Energy Chart, Quick Controls) | 🔄 Phase 7 |
| Real-time Monitoring (Zone Heatmap, PMV/PPD, IAQ, HVAC state) | 🔄 Phase 7 |
| Agent Reasoning Viewer (LangGraph decision timeline, tool calls, explainability) | 🔄 Phase 7 |
| AI vs Baseline Comparison (Energy savings, peak demand, comfort comparison) | 🔄 Phase 7 |
| Historical Run Reports & Export | 🔄 Phase 7 |

## Technology Stack

- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite 6
- **Styling**: Tailwind CSS + Tremor React
- **Charts**: Recharts
- **State Management**: Zustand
- **Icons**: Lucide React

## Development

```bash
# Install dependencies
npm install

# Start development server (http://localhost:3000)
npm run dev

# Type check
npm run type-check

# Lint
npm run lint

# Build for production
npm run build
```

## Docker Build

```bash
docker build -t eco-loop-dashboard .
```
