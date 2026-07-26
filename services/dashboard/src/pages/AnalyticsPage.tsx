import React, { useState } from 'react'
import { useDashboardStore } from '../store/useDashboardStore'
import { StatCard } from '../components/ui/StatCard'
import { TelemetryChart } from '../components/charts/TelemetryChart'
import { BarChart3, Zap, Thermometer, Leaf, DollarSign } from 'lucide-react'

export const AnalyticsPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'energy' | 'comfort' | 'carbon' | 'cost'>('energy')
  const { totalEnergyKwh, peakDemandKw, avgPmv, totalCo2Kg, powerHistory, energyHistory } = useDashboardStore()

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <BarChart3 size={22} className="text-emerald-400" /> Platform Analytics & Intelligence
          </h2>
          <p className="text-xs text-slate-400">
            Real-time energy KPIs, ASHRAE 55 thermal comfort scores, grid carbon emissions, and TOU utility costs.
          </p>
        </div>

        {/* Tab Navigation Buttons */}
        <div className="flex bg-slate-950 p-1 rounded-xl border border-slate-800 text-xs">
          <button
            onClick={() => setActiveTab('energy')}
            className={`px-4 py-2 rounded-lg font-semibold transition-all flex items-center gap-1.5 ${
              activeTab === 'energy' ? 'bg-emerald-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <Zap size={14} /> Energy
          </button>
          <button
            onClick={() => setActiveTab('comfort')}
            className={`px-4 py-2 rounded-lg font-semibold transition-all flex items-center gap-1.5 ${
              activeTab === 'comfort' ? 'bg-emerald-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <Thermometer size={14} /> Comfort
          </button>
          <button
            onClick={() => setActiveTab('carbon')}
            className={`px-4 py-2 rounded-lg font-semibold transition-all flex items-center gap-1.5 ${
              activeTab === 'carbon' ? 'bg-emerald-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <Leaf size={14} /> Carbon
          </button>
          <button
            onClick={() => setActiveTab('cost')}
            className={`px-4 py-2 rounded-lg font-semibold transition-all flex items-center gap-1.5 ${
              activeTab === 'cost' ? 'bg-emerald-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <DollarSign size={14} /> Cost
          </button>
        </div>
      </div>

      {activeTab === 'energy' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <StatCard title="Total Energy Used" value={totalEnergyKwh.toFixed(1)} unit="kWh" />
            <StatCard title="Peak Demand Load" value={peakDemandKw.toFixed(1)} unit="kW" />
            <StatCard title="Energy Intensity" value={(totalEnergyKwh / 1000).toFixed(3)} unit="kWh/m²" />
          </div>
          <TelemetryChart title="Power Demand Curve (kW)" data={powerHistory} color="#22c55e" unit="kW" />
        </div>
      )}

      {activeTab === 'comfort' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <StatCard title="Building PMV Score" value={avgPmv.toFixed(2)} unit="PMV" subtitle="ASHRAE 55 Bounds: ±0.5" />
            <StatCard title="Comfort Hours" value="98.5" unit="%" subtitle="Compliant hours" />
            <StatCard title="PPD Index" value="5.2" unit="%" subtitle="Predicted Dissatisfied" />
          </div>
        </div>
      )}

      {activeTab === 'carbon' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <StatCard title="Total Emissions" value={totalCo2Kg.toFixed(1)} unit="kg CO₂" />
            <StatCard title="Grid Intensity" value="0.82" unit="kg/kWh" subtitle="India Grid Average" />
            <StatCard title="Avoided Carbon" value={(totalCo2Kg * 0.15).toFixed(1)} unit="kg CO₂" trend="15% reduction" trendType="positive" />
          </div>
        </div>
      )}

      {activeTab === 'cost' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <StatCard title="Estimated Utility Cost" value={`$${(totalEnergyKwh * 0.15).toFixed(2)}`} unit="USD" />
            <StatCard title="Peak Demand Charge" value={`$${(peakDemandKw * 15.0).toFixed(2)}`} unit="USD" />
            <StatCard title="Projected Savings" value={`$${(totalEnergyKwh * 0.15 * 0.18).toFixed(2)}`} unit="USD" trend="18% saved" trendType="positive" />
          </div>
        </div>
      )}
    </div>
  )
}
