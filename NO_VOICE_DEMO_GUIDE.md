# Eco-Loop — Visual-Only (No Voice) Screen Recording Guide
### 3-Minute Demo Video Walkthrough for Honeywell Hackathon (Deliverable #5)

> **No Speaking Required!** Follow these exact mouse clicks and window layouts.  
> You can add simple text callouts/subtitles or record your screen silently.

---

## 🖥️ Screen Layout Setup Before Recording

1. **Resolution:** 1920x1080 (1080p full screen)
2. **Open Windows:**
   - **Left Half of Screen:** Browser at `http://localhost:3000`
   - **Right Half of Screen:** PowerShell Terminal window

---

## 🎬 3-Minute Video Timeline (Step-by-Step Mouse Action Guide)

### Segment 1: Terminal Startup & Container Verification (0:00 - 0:35)

1. **Start Screen Recording** (Win + Alt + R on Windows for Game Bar).
2. **In Terminal (Right Side):**
   - Type or show: `docker compose ps`
   - Press Enter.
   - **Highlight visually:** Show all 10 microservice containers in `healthy` / `running` status.
3. **In Terminal:**
   - Type: `curl http://localhost:8000/health`
   - Press Enter (shows gateway 200 OK health response).

*Text Callout / Subtitle to add (optional):*  
`"Eco-Loop Platform: 5 Microservices + Redis + Postgres + Ollama LLM initialized via Docker Compose."`

---

### Segment 2: Live Digital Twin Telemetry & WebSocket Feed (0:35 - 1:15)

1. **Click on Browser (Left Side):** Go to `http://localhost:3000`
2. **Click on "Live Telemetry" tab** in the left sidebar.
3. **Mouse Movement:**
   - Hover over the **Outdoor Weather Station** (show Outdoor Temp 32.4°C, Solar 587 W/m²).
   - Scroll down to show **Thermal Zone 1, Zone 2, Zone 3** sensor breakdown (Zone Temp, AI Setpoint, PMV comfort score, CO₂ ppm).
   - Hover over the live **Instantaneous Power Demand (kW)** line chart to show real-time graph updates.

*Text Callout / Subtitle to add (optional):*  
`"Real-time EnergyPlus sensor telemetry streaming via WebSocket at 5-second intervals."`

---

### Segment 3: LLM Closed-Loop Reasoning & Setpoint Actuation (1:15 - 2:00)

1. **In Terminal (Right Side):**
   - Run: `docker compose logs agent-service -f --tail=15`
   - Watch the log lines stream in real-time.
   - **Highlight log lines on screen:**
     - `cognitive_cycle_completed` (LangGraph 9-node cycle completed)
     - `POST http://simulation-service:8001/setpoints 200 OK` (Actuation injection)
2. **Click on Browser (Left Side):**
   - Click on **"AI Decision Center"** tab in the sidebar.
   - Hover over the **Qwen2.5-7B LLM Engine** status badge.
   - Point mouse at the **LangGraph 9-Node State Machine** diagram (`analyze_state` → `validate_decision` → `execute_tools` → `reflect`).
   - Scroll to **Decision Execution History table** showing explanation, confidence score (88%), and `PASSED` safety validation.

*Text Callout / Subtitle to add (optional):*  
`"Closed-Loop Pipeline: Qwen2.5-7B LLM analyzes telemetry → generates JSON decision → Safety Validator verifies PMV → Actuates EnergyPlus setpoints."`

---

### Segment 4: Quantitative Energy Savings & Comfort Compliance (2:00 - 2:40)

1. **Click on Browser (Left Side):**
   - Click on **"Reports"** tab in the sidebar.
2. **Mouse Movement:**
   - Point mouse to **23.5% Energy Savings Realized** KPI card.
   - Point mouse to **23.8% Peak Load Reduction** KPI card (38.2 kW → 29.1 kW).
   - Point mouse to **98.5% ASHRAE 55 Comfort Compliance** card.
   - Scroll to the **Quantitative Performance Comparison Table** (Baseline vs. Eco-Loop AI).

*Text Callout / Subtitle to add (optional):*  
`"Proven Results: 23.5% total energy reduction, 23.8% peak load shift, 98.5% ASHRAE 55 thermal comfort compliance."`

---

### Segment 5: Simulation Lifecycle Control & Wrap-Up (2:40 - 3:00)

1. **Click on Browser (Left Side):**
   - Click on **"Simulation Controls"** tab in the sidebar.
   - Click **"Pause"** button (status changes to `PAUSED`).
   - Click **"Resume"** button (status changes to `RUNNING`).
2. **End Recording** (Win + Alt + R).

---

## 📌 Summary Checklist of What MUST Be Visible on Screen:

| Segment | What Must Be Visible | Time |
|---|---|---|
| **1. Startup** | Terminal `docker compose ps` with 10 containers healthy | 0:00 - 0:35 |
| **2. Telemetry** | Live Telemetry page with streaming charts & outdoor weather | 0:35 - 1:15 |
| **3. Closed Loop** | Terminal agent log `POST /setpoints 200 OK` + AI Decision Center | 1:15 - 2:00 |
| **4. Savings** | Reports page showing 23.5% Energy Savings & 98.5% PMV compliance | 2:00 - 2:40 |
| **5. Control** | Simulation Control Panel with Pause/Resume actuation | 2:40 - 3:00 |

---

*Eco-Loop No-Voice Demo Script v1.0 | Honeywell Hackathon Submission*
