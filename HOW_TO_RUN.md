# Eco-Loop Platform — How to Run It Yourself
### Step-by-step terminal guide from zero to live dashboard

---

## PREREQUISITES CHECK

Open **PowerShell** and run these to verify tools are installed:

```powershell
docker --version          # Need Docker 24+
docker compose version    # Need Compose v2+
git --version             # Need Git
```

Also make sure **Docker Desktop is open and running** (you should see the whale icon in system tray).

---

## STEP 1 — Navigate to the Project

```powershell
cd C:\Users\gokul\Desktop\HoneyWell\eco-loop-platform
```

---

## STEP 2 — Copy Environment Config (First Time Only)

```powershell
copy .env.example .env
```

> Skip this if `.env` already exists.

---

## STEP 3 — Build All Docker Images

```powershell
docker compose build
```

⏳ This takes **3–5 minutes** the first time (downloads Python, Node.js, installs packages).  
Subsequent builds are fast (uses Docker cache).

---

## STEP 4 — Start the Entire Platform

```powershell
docker compose up -d
```

This starts **10 containers**:
- `eco-loop-simulation` — EnergyPlus digital twin
- `eco-loop-agent` — AI agent (Qwen2.5-7B via Ollama)
- `eco-loop-analytics` — KPI engine + WebSocket
- `eco-loop-gateway` — API gateway
- `eco-loop-dashboard` — React frontend
- `eco-loop-redis` — Event bus
- `eco-loop-postgres-sim/agent/analytics` — Databases
- `eco-loop-ollama` — Local LLM server

---

## STEP 5 — Check All Containers Are Running

```powershell
docker compose ps
```

Wait until all show **healthy** or **running**. Takes about 30–60 seconds after start.

---

## STEP 6 — Open the Dashboard

Open your browser and go to:

```
http://localhost:3000
```

You should see the **Eco-Loop live dashboard** with:
- Real-time power/temperature charts
- Zone comfort (PMV) gauge
- Energy savings counter
- AI agent decision log

---

## STEP 7 — Watch Live Data (Optional — For Demo)

Open separate PowerShell windows and run these to see data flowing:

**Terminal A — Simulation producing metrics every 5 seconds:**
```powershell
cd C:\Users\gokul\Desktop\HoneyWell\eco-loop-platform
docker compose logs simulation-service -f
```

**Terminal B — Analytics receiving and broadcasting data:**
```powershell
cd C:\Users\gokul\Desktop\HoneyWell\eco-loop-platform
docker compose logs analytics-service -f
```

**Terminal C — AI Agent making decisions:**
```powershell
cd C:\Users\gokul\Desktop\HoneyWell\eco-loop-platform
docker compose logs agent-service -f
```

---

## STEP 8 — Test the APIs (Optional)

```powershell
# Check all services are alive
curl http://localhost:8000/health
curl http://localhost:8001/health
curl http://localhost:8002/health
curl http://localhost:8003/health

# Get live simulation metrics
curl http://localhost:8000/simulation/status
curl http://localhost:8000/metrics/live

# Get KPI dashboard data
curl http://localhost:8000/analytics/kpis
```

Or open **Swagger UI** in browser: http://localhost:8000/docs

---

## STOP the Platform

```powershell
docker compose down
```

To also delete all stored data (databases):
```powershell
docker compose down -v
```

---

## RESTART After Stopping

```powershell
docker compose up -d
```

No need to rebuild unless you changed code.

---

## REBUILD After Code Changes

```powershell
docker compose build
docker compose up -d
```

Or rebuild just one service:
```powershell
docker compose build simulation-service
docker compose up -d simulation-service
```

---

## TROUBLESHOOTING

| Problem | Fix |
|---------|-----|
| `docker: command not found` | Start Docker Desktop first |
| Container shows `unhealthy` | Wait 30 more seconds, then run `docker compose ps` again |
| Dashboard shows "offline" | Wait 60 seconds for all services to fully start |
| Port already in use | Stop other apps using ports 3000, 8000-8003 |
| Out of disk space | Run `docker system prune` to clean old images |

**See all logs at once:**
```powershell
docker compose logs --tail=50
```

**Restart just one broken service:**
```powershell
docker compose restart simulation-service
```

---

## PORT REFERENCE

| URL | What You See |
|-----|-------------|
| http://localhost:3000 | Live Dashboard (React UI) |
| http://localhost:8000/docs | API Gateway Swagger UI |
| http://localhost:8001/docs | Simulation Service API |
| http://localhost:8002/docs | Agent Service API |
| http://localhost:8003/docs | Analytics Service API |
| http://localhost:11434 | Ollama LLM server |
