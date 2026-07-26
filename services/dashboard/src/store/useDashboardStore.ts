/**
 * Dashboard & Telemetry Zustand Store
 */

import { create } from 'zustand'
import { apiService } from '../services/api'
import { AlertItem, BuildingMetrics, DashboardRecord, KPISnapshot, SimulationStatusType, UnifiedDashboardData } from '../types'

interface DashboardState {
  simulationStatus: SimulationStatusType
  currentTimestep: number
  totalEnergyKwh: number
  peakDemandKw: number
  currentPowerKw: number
  avgPmv: number
  totalCo2Kg: number
  wsConnected: boolean
  latestExplanation: string
  liveMetrics: BuildingMetrics | null
  alerts: AlertItem[]
  energyHistory: Array<{ timestamp: string; value: number }>
  powerHistory: Array<{ timestamp: string; value: number }>
  isLoading: boolean

  fetchUnifiedDashboard: () => Promise<void>
  updateFromWebSocket: (record: DashboardRecord) => void
  setWsConnected: (connected: boolean) => void
}

export const useDashboardStore = create<DashboardState>((set, get) => ({
  simulationStatus: 'IDLE',
  currentTimestep: 0,
  totalEnergyKwh: 0,
  peakDemandKw: 0,
  currentPowerKw: 0,
  avgPmv: 0.0,
  totalCo2Kg: 0,
  wsConnected: false,
  latestExplanation: 'Operating in autonomous AI optimization mode.',
  liveMetrics: null,
  alerts: [],
  energyHistory: [],
  powerHistory: [],
  isLoading: false,

  fetchUnifiedDashboard: async () => {
    set({ isLoading: true })
    try {
      const data: UnifiedDashboardData = await apiService.getUnifiedDashboard()
      const simStatus = data.simulation?.status?.status || 'IDLE'
      const kpis = data.analytics?.dashboard_record?.kpis

      set({
        simulationStatus: simStatus,
        currentTimestep: data.simulation?.status?.current_timestep || 0,
        liveMetrics: data.simulation?.live_metrics || null,
        alerts: data.analytics?.alerts || [],
        totalEnergyKwh: kpis?.total_energy_kwh || 0,
        peakDemandKw: kpis?.peak_demand_kw || 0,
        currentPowerKw: kpis?.current_power_kw || 0,
        avgPmv: kpis?.building_comfort?.avg_pmv || 0,
        totalCo2Kg: kpis?.carbon?.total_co2_kg || 0,
        latestExplanation: kpis?.latest_explanation || 'Operating in autonomous AI optimization mode.',
        energyHistory: data.analytics?.dashboard_record?.recent_energy || [],
        powerHistory: data.analytics?.dashboard_record?.recent_power || [],
        isLoading: false,
      })
    } catch (e) {
      set({ isLoading: false })
    }
  },

  updateFromWebSocket: (record: DashboardRecord) => {
    const kpis = record.kpis
    set({
      totalEnergyKwh: kpis.total_energy_kwh,
      peakDemandKw: kpis.peak_demand_kw,
      currentPowerKw: kpis.current_power_kw,
      avgPmv: kpis.building_comfort?.avg_pmv || 0,
      totalCo2Kg: kpis.carbon?.total_co2_kg || 0,
      latestExplanation: kpis.latest_explanation || get().latestExplanation,
      energyHistory: record.recent_energy || get().energyHistory,
      powerHistory: record.recent_power || get().powerHistory,
    })
  },

  setWsConnected: (connected: boolean) => set({ wsConnected: connected }),
}))
