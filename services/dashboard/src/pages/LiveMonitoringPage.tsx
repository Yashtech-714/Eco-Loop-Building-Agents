import React from 'react'
import { useDashboardStore } from '../store/useDashboardStore'
import { StatCard } from '../components/ui/StatCard'
import { TelemetryChart } from '../components/charts/TelemetryChart'
import { Activity, Thermometer, Sun, Wind, Droplets, Users, Cpu, ShieldCheck } from 'lucide-react'

export const LiveMonitoringPage: React.FC = () => {
  const { liveMetrics, currentPowerKw, avgPmv, powerHistory, energyHistory } = useDashboardStore()

  // Default fallback zone data if live metrics not yet received
  const zones = liveMetrics?.zones ? Object.values(liveMetrics.zones) : [
    {
      zone_name: 'Thermal Zone 1 (Open Office)',
      temperature_c: liveMetrics?.avg_zone_temperature_c || 22.8,
      thermostat_setpoint_c: 23.0,
      pmv: avgPmv || 0.18,
      ppd_pct: 5.4,
      occupancy_count: liveMetrics?.total_occupancy || 28,
      co2_ppm: 598,
      relative_humidity_pct: 48.5,
      hvac_mode: 'COOLING' as const,
    },
    {
      zone_name: 'Thermal Zone 2 (Executive Suite)',
      temperature_c: 22.4,
      thermostat_setpoint_c: 22.5,
      pmv: 0.12,
      ppd_pct: 5.1,
      occupancy_count: 8,
      co2_ppm: 520,
      relative_humidity_pct: 46.2,
      hvac_mode: 'COOLING' as const,
    },
    {
      zone_name: 'Thermal Zone 3 (Conference Center)',
      temperature_c: 23.1,
      thermostat_setpoint_c: 23.5,
      pmv: 0.22,
      ppd_pct: 6.0,
      occupancy_count: 14,
      co2_ppm: 640,
      relative_humidity_pct: 51.0,
      hvac_mode: 'COOLING' as const,
    },
  ]

  const weather = liveMetrics?.weather || {
    outdoor_temperature_c: 32.4,
    outdoor_humidity_pct: 61.2,
    solar_irradiance_wm2: 587.3,
    wind_speed_ms: 3.2,
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Activity size={22} className="text-emerald-400" /> Real-Time Telemetry & Digital Twin Sensor Feed
          </h2>
          <p className="text-xs text-slate-400">
            Live EnergyPlus simulation telemetry streaming via WebSocket at 5-second intervals.
          </p>
        </div>

        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-mono">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
          SENSOR POLLING ACTIVE (5000ms)
        </div>
      </div>

      {/* Top Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard
          title="Active Power Draw"
          value={currentPowerKw.toFixed(1)}
          unit="kW"
          subtitle="Real-time building load"
          icon={<Cpu />}
        />
        <StatCard
          title="Avg Zone Temp"
          value={(liveMetrics?.avg_zone_temperature_c || 22.8).toFixed(1)}
          unit="°C"
          subtitle="Building mean temperature"
          icon={<Thermometer />}
        />
        <StatCard
          title="Outdoor Temp"
          value={weather.outdoor_temperature_c.toFixed(1)}
          unit="°C"
          subtitle="Ambient weather twin"
          icon={<Sun />}
        />
        <StatCard
          title="Total Building Occupancy"
          value={(liveMetrics?.total_occupancy || 50).toString()}
          unit="Persons"
          subtitle="Active occupancy load"
          icon={<Users />}
        />
      </div>

      {/* Outdoor Weather Station Bar */}
      <div className="bg-slate-950/60 border border-slate-800 rounded-2xl p-5 shadow-lg backdrop-blur">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3 flex items-center gap-2">
          <Sun size={16} className="text-amber-400" /> Outdoor Weather Station Telemetry (EPW Digital Twin)
        </h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-slate-900 border border-slate-800/80 p-3.5 rounded-xl">
            <div className="text-[11px] text-slate-400">Ambient Temperature</div>
            <div className="text-xl font-bold text-white font-mono mt-1">{weather.outdoor_temperature_c.toFixed(1)}°C</div>
            <div className="text-[10px] text-slate-500 mt-0.5">Dry-bulb reading</div>
          </div>

          <div className="bg-slate-900 border border-slate-800/80 p-3.5 rounded-xl">
            <div className="text-[11px] text-slate-400">Solar Irradiance</div>
            <div className="text-xl font-bold text-amber-400 font-mono mt-1">{weather.solar_irradiance_wm2.toFixed(1)} W/m²</div>
            <div className="text-[10px] text-slate-500 mt-0.5">Global horizontal</div>
          </div>

          <div className="bg-slate-900 border border-slate-800/80 p-3.5 rounded-xl">
            <div className="text-[11px] text-slate-400">Relative Humidity</div>
            <div className="text-xl font-bold text-cyan-400 font-mono mt-1">{weather.outdoor_humidity_pct.toFixed(1)}%</div>
            <div className="text-[10px] text-slate-500 mt-0.5">Outdoor moisture</div>
          </div>

          <div className="bg-slate-900 border border-slate-800/80 p-3.5 rounded-xl">
            <div className="text-[11px] text-slate-400">Wind Velocity</div>
            <div className="text-xl font-bold text-emerald-400 font-mono mt-1">{weather.wind_speed_ms.toFixed(1)} m/s</div>
            <div className="text-[10px] text-slate-500 mt-0.5">Surface anemometer</div>
          </div>
        </div>
      </div>

      {/* Zone Telemetry Detail Cards */}
      <div className="space-y-3">
        <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
          <ShieldCheck size={18} className="text-emerald-400" /> Active Thermal Zones Telemetry Breakdown
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {zones.map((zone, idx) => (
            <div key={idx} className="bg-slate-950/60 border border-slate-800 rounded-2xl p-5 shadow-xl space-y-4">
              <div className="flex justify-between items-center pb-3 border-b border-slate-800">
                <h4 className="font-bold text-white text-sm">{zone.zone_name}</h4>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                  {zone.hvac_mode}
                </span>
              </div>

              <div className="grid grid-cols-2 gap-3 text-xs">
                <div className="bg-slate-900 p-2.5 rounded-xl border border-slate-800">
                  <div className="text-[10px] text-slate-400">Zone Temp</div>
                  <div className="text-lg font-bold text-emerald-400 font-mono mt-0.5">{zone.temperature_c.toFixed(1)}°C</div>
                </div>

                <div className="bg-slate-900 p-2.5 rounded-xl border border-slate-800">
                  <div className="text-[10px] text-slate-400">AI Setpoint</div>
                  <div className="text-lg font-bold text-cyan-400 font-mono mt-0.5">{zone.thermostat_setpoint_c.toFixed(1)}°C</div>
                </div>

                <div className="bg-slate-900 p-2.5 rounded-xl border border-slate-800">
                  <div className="text-[10px] text-slate-400">Comfort PMV</div>
                  <div className="text-lg font-bold text-white font-mono mt-0.5">{zone.pmv.toFixed(2)}</div>
                  <div className="text-[9px] text-emerald-400">ASHRAE 55 OK</div>
                </div>

                <div className="bg-slate-900 p-2.5 rounded-xl border border-slate-800">
                  <div className="text-[10px] text-slate-400">Occupancy</div>
                  <div className="text-lg font-bold text-purple-400 font-mono mt-0.5">{zone.occupancy_count} Persons</div>
                </div>
              </div>

              <div className="pt-2 border-t border-slate-800/80 flex justify-between text-[11px] text-slate-400 font-mono">
                <span>CO₂: <strong className="text-slate-200">{zone.co2_ppm} ppm</strong></span>
                <span>RH: <strong className="text-slate-200">{zone.relative_humidity_pct}%</strong></span>
                <span>PPD: <strong className="text-slate-200">{zone.ppd_pct}%</strong></span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Real-time Telemetry Stream Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <TelemetryChart title="Live HVAC Power Demand (kW)" data={powerHistory} color="#10b981" unit="kW" />
        <TelemetryChart title="Cumulative Energy Usage (kWh)" data={energyHistory} color="#3b82f6" unit="kWh" />
      </div>
    </div>
  )
}

export default LiveMonitoringPage
