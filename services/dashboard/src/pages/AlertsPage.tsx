import React, { useState } from 'react'
import { useDashboardStore } from '../store/useDashboardStore'
import { AlertTriangle, ShieldAlert, CheckCircle, Bell, Filter, Info } from 'lucide-react'

export const AlertsPage: React.FC = () => {
  const { alerts } = useDashboardStore()
  const [filter, setFilter] = useState<'ALL' | 'CRITICAL' | 'WARNING' | 'INFO'>('ALL')
  const [ackedAlerts, setAckedAlerts] = useState<string[]>([])

  // Default system alerts if no live alerts received
  const displayAlerts = alerts.length > 0 ? alerts : [
    {
      alert_id: 'alt-1',
      severity: 'WARNING' as const,
      category: 'Thermal Comfort',
      message: 'Zone 1 PMV reached +0.38 during peak solar irradiance. AI agent adjusting setpoint.',
      created_at: '10 min ago',
    },
    {
      alert_id: 'alt-2',
      severity: 'INFO' as const,
      category: 'Energy Optimization',
      message: 'Pre-cooling cycle completed successfully. Saved 8.4 kWh during morning ramp.',
      created_at: '25 min ago',
    },
    {
      alert_id: 'alt-3',
      severity: 'CRITICAL' as const,
      category: 'HVAC Constraint',
      message: 'High electrical load peak attempt blocked by Safety Constraint Validator (limit 35 kW).',
      created_at: '1 hr ago',
    },
  ]

  const filtered = displayAlerts.filter((a) => {
    if (ackedAlerts.includes(a.alert_id)) return false
    if (filter === 'ALL') return true
    return a.severity === filter
  })

  const criticalCount = displayAlerts.filter((a) => a.severity === 'CRITICAL' && !ackedAlerts.includes(a.alert_id)).length
  const warningCount = displayAlerts.filter((a) => a.severity === 'WARNING' && !ackedAlerts.includes(a.alert_id)).length
  const infoCount = displayAlerts.filter((a) => a.severity === 'INFO' && !ackedAlerts.includes(a.alert_id)).length

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <AlertTriangle size={22} className="text-amber-400" /> System & Thermal Comfort Alert Center
          </h2>
          <p className="text-xs text-slate-400">
            Real-time notifications for HVAC constraint violations, thermal comfort deviations, and safety overrides.
          </p>
        </div>

        <div className="flex bg-slate-950 p-1 rounded-xl border border-slate-800 text-xs">
          <button
            onClick={() => setFilter('ALL')}
            className={`px-3 py-1.5 rounded-lg font-semibold transition-all ${
              filter === 'ALL' ? 'bg-slate-800 text-white' : 'text-slate-400 hover:text-white'
            }`}
          >
            All ({displayAlerts.length - ackedAlerts.length})
          </button>
          <button
            onClick={() => setFilter('CRITICAL')}
            className={`px-3 py-1.5 rounded-lg font-semibold transition-all ${
              filter === 'CRITICAL' ? 'bg-rose-600 text-white' : 'text-rose-400 hover:text-white'
            }`}
          >
            Critical ({criticalCount})
          </button>
          <button
            onClick={() => setFilter('WARNING')}
            className={`px-3 py-1.5 rounded-lg font-semibold transition-all ${
              filter === 'WARNING' ? 'bg-amber-600 text-white' : 'text-amber-400 hover:text-white'
            }`}
          >
            Warning ({warningCount})
          </button>
          <button
            onClick={() => setFilter('INFO')}
            className={`px-3 py-1.5 rounded-lg font-semibold transition-all ${
              filter === 'INFO' ? 'bg-emerald-600 text-white' : 'text-emerald-400 hover:text-white'
            }`}
          >
            Info ({infoCount})
          </button>
        </div>
      </div>

      {/* Threshold Status Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-slate-950/60 border border-slate-800 p-4 rounded-2xl">
          <div className="text-[11px] text-slate-400 font-semibold uppercase flex items-center gap-1.5">
            <ShieldAlert size={14} className="text-rose-400" /> Comfort Threshold (PMV)
          </div>
          <div className="text-xl font-bold text-white font-mono mt-1">±0.50 PMV</div>
          <div className="text-[10px] text-emerald-400 mt-0.5 font-mono">ASHRAE Standard 55 Boundary</div>
        </div>

        <div className="bg-slate-950/60 border border-slate-800 p-4 rounded-2xl">
          <div className="text-[11px] text-slate-400 font-semibold uppercase flex items-center gap-1.5">
            <Bell size={14} className="text-amber-400" /> Max Setpoint Rate of Change
          </div>
          <div className="text-xl font-bold text-white font-mono mt-1">3.0°C / timestep</div>
          <div className="text-[10px] text-slate-400 mt-0.5 font-mono">HVAC Actuator Protection</div>
        </div>

        <div className="bg-slate-950/60 border border-slate-800 p-4 rounded-2xl">
          <div className="text-[11px] text-slate-400 font-semibold uppercase flex items-center gap-1.5">
            <Info size={14} className="text-cyan-400" /> Peak Demand Threshold
          </div>
          <div className="text-xl font-bold text-cyan-400 font-mono mt-1">45.0 kW</div>
          <div className="text-[10px] text-slate-400 mt-0.5 font-mono">Utility TOU Grid Tariff Limit</div>
        </div>
      </div>

      {/* Alerts Feed List */}
      <div className="bg-slate-950/60 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
        <div className="flex justify-between items-center">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <Filter size={16} className="text-emerald-400" /> Active Alert Stream ({filtered.length})
          </h3>
          {filtered.length > 0 && (
            <button
              onClick={() => setAckedAlerts(displayAlerts.map((a) => a.alert_id))}
              className="text-xs text-slate-400 hover:text-emerald-400 transition-colors font-mono"
            >
              Acknowledge All
            </button>
          )}
        </div>

        {filtered.length > 0 ? (
          <div className="space-y-3">
            {filtered.map((a) => (
              <div
                key={a.alert_id}
                className="flex items-center justify-between p-4 rounded-xl bg-slate-900 border border-slate-800 text-xs shadow-sm hover:border-slate-700 transition-all"
              >
                <div className="flex items-center gap-3">
                  <span
                    className={`px-2.5 py-1 rounded text-[10px] font-bold ${
                      a.severity === 'CRITICAL'
                        ? 'bg-rose-500/20 text-rose-400 border border-rose-500/30'
                        : a.severity === 'WARNING'
                        ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                        : 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                    }`}
                  >
                    {a.severity}
                  </span>
                  <div>
                    <div className="font-bold text-slate-200">{a.category}</div>
                    <div className="text-slate-400 text-xs mt-0.5">{a.message}</div>
                  </div>
                </div>

                <div className="flex items-center gap-4">
                  <span className="text-slate-500 font-mono text-[11px]">{a.created_at}</span>
                  <button
                    onClick={() => setAckedAlerts([...ackedAlerts, a.alert_id])}
                    className="px-3 py-1.5 bg-slate-800 hover:bg-emerald-600 text-slate-300 hover:text-white rounded-lg text-[11px] font-semibold transition-colors flex items-center gap-1"
                  >
                    <CheckCircle size={12} /> Acknowledge
                  </button>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-12 text-xs text-slate-500 font-mono space-y-2">
            <CheckCircle size={32} className="mx-auto text-emerald-500/40" />
            <div>No active alerts in this view. All platform systems operating normally.</div>
          </div>
        )}
      </div>
    </div>
  )
}

export default AlertsPage
