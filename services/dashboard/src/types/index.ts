/**
 * TypeScript Data Models for Eco-Loop Dashboard
 */

export type UserRole = 'Admin' | 'Operator' | 'Viewer'

export interface UserProfile {
  username: string
  role: UserRole
}

export interface AuthTokens {
  access_token: string
  refresh_token: string
  user_role: UserRole
}

export type SimulationStatusType = 'IDLE' | 'RUNNING' | 'PAUSED' | 'COMPLETED' | 'ERROR'

export interface ZoneTelemetry {
  zone_name: string
  temperature_c: number
  thermostat_setpoint_c: number
  pmv: number
  ppd_pct: number
  occupancy_count: number
  co2_ppm: number
  relative_humidity_pct: number
  hvac_mode: 'COOLING' | 'HEATING' | 'FAN_ONLY' | 'OFF'
}

export interface WeatherData {
  outdoor_temperature_c: number
  outdoor_humidity_pct: number
  solar_irradiance_wm2: number
  wind_speed_ms: number
}

export interface BuildingMetrics {
  simulation_id: string
  timestep: number
  sim_time: string
  zones: Record<string, ZoneTelemetry>
  hvac_power_w: number
  lighting_power_w: number
  equipment_power_w: number
  total_power_w: number
  cumulative_energy_kwh: number
  weather: WeatherData
  avg_zone_temperature_c: number
  avg_pmv: number
  total_occupancy: number
}

export interface AgentDecision {
  decision_id: string
  simulation_id: string
  timestep: number
  explanation: string
  confidence_score: number
  llm_model: string
  inference_latency_ms: number
  proposed_setpoints: Record<string, number>
  created_at: string
}

export interface AlertItem {
  alert_id: string
  severity: 'INFO' | 'WARNING' | 'CRITICAL'
  category: string
  message: string
  created_at: string
}

export interface KPISnapshot {
  simulation_id: string
  timestep: number
  total_energy_kwh: number
  current_power_kw: number
  peak_demand_kw: number
  building_comfort?: {
    avg_pmv: number
    avg_ppd_pct: number
    comfort_pct: number
  }
  carbon?: {
    total_co2_kg: number
    carbon_savings_kg?: number
    carbon_savings_pct?: number
  }
  latest_explanation: string
}

export interface DashboardRecord {
  simulation_id: string
  kpis: KPISnapshot
  zone_comfort?: Record<string, any>
  recent_energy?: Array<{ timestamp: string; value: number }>
  recent_power?: Array<{ timestamp: string; value: number }>
}

export interface UnifiedDashboardData {
  simulation?: {
    status?: {
      status: SimulationStatusType
      current_timestep: number
      total_energy_kwh: number
    }
    live_metrics?: BuildingMetrics
  }
  agent?: {
    status?: {
      is_running: boolean
      decisions_made: number
      llm_model: string
    }
    recent_decisions?: Array<{ summary: string }>
  }
  analytics?: {
    dashboard_record?: DashboardRecord
    alerts?: AlertItem[]
  }
}
