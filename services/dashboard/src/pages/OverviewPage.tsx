import React, { useEffect } from 'react'
import { useDashboardStore } from '../store/useDashboardStore'
import { StatCard } from '../components/ui/StatCard'
import { TelemetryChart } from '../components/charts/TelemetryChart'
import { Zap, Activity, Thermometer, DollarSign, Leaf, Brain, AlertTriangle } from 'lucide-react'

export const OverviewPage: React.FC = () => {
  const {
    simulationStatus,
    currentTimestep,
    totalEnergyKwh,
    peakDemandKw,
    currentPowerKw,
    avgPmv,
    totalCo2Kg,
    latestExplanation,
    alerts,
    powerHistory,
    energyHistory,
    fetchUnifiedDashboard,
  } = useDashboardStore()

  useEffect(() => {
    fetchUnifiedDashboard()
    const interval = setInterval(fetchUnifiedDashboard, 10000)
    return () => clearInterval(interval)
  }, [fetchUnifiedDashboard])

  return (
    <div className="space-y-6">
      {/* Top Banner & Explanation */}
      <div className="bg-slate-950/60 border border-slate-800 p-6 rounded-2xl shadow-xl flex justify-between items-center backdrop-blur">
        <div className="space-y-1">
          <div className="inline-flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-emerald-400">
            <Brain size={16} /> Autonomous AI Agent Decision Engine
          </div>
          <p className="text-base text-slate-200 font-medium leading-relaxed max-w-3xl">
            "{latestExplanation}"
          </p>
        </div>

        <div className="text-right font-mono text-xs text-slate-400 space-y-1">
          <div>Timestep: <span className="text-emerald-400 font-bold">{currentTimestep}</span></div>
          <div>Status: <span className="text-white font-bold">{simulationStatus}</span></div>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
        <StatCard
          title="Current Power"
          value={currentPowerKw.toFixed(1)}
          unit="kW"
          subtitle="Instantaneous demand"
          icon={<Zap />}
        />
        <StatCard
          title="Total Energy"
          value={totalEnergyKwh.toFixed(1)}
          unit="kWh"
          subtitle="Cumulative usage"
          icon={<Activity />}
        />
        <StatCard
          title="Thermal Comfort"
          value={avgPmv.toFixed(2)}
          unit="PMV"
          subtitle="ASHRAE 55 Target: 0.0"
          trend={Math.abs(avgPmv) <= 0.5 ? "Comfortable" : "Uncomfortable"}
          trendType={Math.abs(avgPmv) <= 0.5 ? "positive" : "negative"}
          icon={<Thermometer />}
        />
        <StatCard
          title="Peak Demand"
          value={peakDemandKw.toFixed(1)}
          unit="kW"
          subtitle="Maximum power load"
          icon={<DollarSign />}
        />
        <StatCard
          title="Carbon Footprint"
          value={totalCo2Kg.toFixed(1)}
          unit="kg CO₂"
          subtitle="Emissions generated"
          icon={<Leaf />}
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <TelemetryChart
          title="Instantaneous Power Draw (kW)"
          data={powerHistory}
          color="#22c55e"
          unit="kW"
        />
        <TelemetryChart
          title="Cumulative Energy Consumption (kWh)"
          data={energyHistory}
          color="#3b82f6"
          unit="kWh"
        />
      </div>

      {/* Active Alerts Table */}
      <div className="bg-slate-950/60 border border-slate-800 rounded-xl p-5 shadow-lg">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
            <AlertTriangle size={16} className="text-amber-400" /> Active System Alerts ({alerts.length})
          </h3>
        </div>

        {alerts.length > 0 ? (
          <div className="space-y-2">
            {alerts.map((a, idx) => (
              <div
                key={idx}
                className="flex items-center justify-between p-3 rounded-lg bg-slate-900 border border-slate-800 text-xs"
              >
                <div className="flex items-center gap-3">
                  <span
                    className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      a.severity === 'CRITICAL'
                        ? 'bg-rose-500/20 text-rose-400 border border-rose-500/30'
                        : 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                    }`}
                  >
                    {a.severity}
                  </span>
                  <span className="font-semibold text-slate-200">{a.category}</span>
                  <span className="text-slate-400">{a.message}</span>
                </div>
                <span className="text-slate-500 font-mono">{a.created_at}</span>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-6 text-xs text-slate-500 font-mono">
            No active alerts. All systems operating normally.
          </div>
        )}
      </div>
    </div>
  )
}
