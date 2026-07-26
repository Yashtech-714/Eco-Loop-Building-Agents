import React, { useState } from 'react'
import { Settings, Save, CheckCircle2, ShieldCheck, Cpu, Sliders, Bell } from 'lucide-react'

export const SettingsPage: React.FC = () => {
  const [minSetpoint, setMinSetpoint] = useState('20.0')
  const [maxSetpoint, setMaxSetpoint] = useState('26.0')
  const [maxDelta, setMaxDelta] = useState('3.0')
  const [targetPmv, setTargetPmv] = useState('0.0')
  const [pmvTolerance, setPmvTolerance] = useState('0.5')
  const [llmModel, setLlmModel] = useState('qwen2.5:7b')
  const [decisionInterval, setDecisionInterval] = useState('3')
  const [savedMsg, setSavedMsg] = useState('')

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault()
    setSavedMsg('Platform settings and safety thresholds saved successfully.')
    setTimeout(() => setSavedMsg(''), 3000)
  }

  return (
    <div className="max-w-4xl space-y-6">
      {/* Header */}
      <div className="space-y-1">
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Settings size={22} className="text-emerald-400" /> Platform Configuration & System Thresholds
        </h2>
        <p className="text-xs text-slate-400">
          Configure HVAC safety boundaries, LLM decision cycle stride, thermal comfort targets, and system parameters.
        </p>
      </div>

      {savedMsg && (
        <div className="p-4 bg-emerald-500/10 border border-emerald-500/20 rounded-xl text-xs text-emerald-400 font-medium flex items-center gap-2">
          <CheckCircle2 size={16} /> {savedMsg}
        </div>
      )}

      <form onSubmit={handleSave} className="space-y-6">
        {/* Section 1: HVAC Safety Constraints */}
        <div className="bg-slate-950/60 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
          <h3 className="text-sm font-bold text-white flex items-center gap-2 border-b border-slate-800 pb-3">
            <ShieldCheck size={18} className="text-emerald-400" /> HVAC Safety Constraint Boundaries
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            <div className="space-y-1.5">
              <label className="text-slate-300 font-medium">Minimum Cooling Setpoint (°C)</label>
              <input
                type="number"
                step="0.5"
                value={minSetpoint}
                onChange={(e) => setMinSetpoint(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-white font-mono focus:border-emerald-500 outline-none"
              />
              <span className="text-[10px] text-slate-500">HVAC chiller lower thermal bound</span>
            </div>

            <div className="space-y-1.5">
              <label className="text-slate-300 font-medium">Maximum Cooling Setpoint (°C)</label>
              <input
                type="number"
                step="0.5"
                value={maxSetpoint}
                onChange={(e) => setMaxSetpoint(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-white font-mono focus:border-emerald-500 outline-none"
              />
              <span className="text-[10px] text-slate-500">HVAC upper thermostat bound</span>
            </div>

            <div className="space-y-1.5">
              <label className="text-slate-300 font-medium">Max ΔSetpoint per Timestep (°C)</label>
              <input
                type="number"
                step="0.5"
                value={maxDelta}
                onChange={(e) => setMaxDelta(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-white font-mono focus:border-emerald-500 outline-none"
              />
              <span className="text-[10px] text-slate-500">Actuator protection rate limit</span>
            </div>
          </div>
        </div>

        {/* Section 2: Thermal Comfort Targets */}
        <div className="bg-slate-950/60 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
          <h3 className="text-sm font-bold text-white flex items-center gap-2 border-b border-slate-800 pb-3">
            <Sliders size={18} className="text-cyan-400" /> ASHRAE 55 Thermal Comfort Parameters
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div className="space-y-1.5">
              <label className="text-slate-300 font-medium">Target PMV Center Score</label>
              <input
                type="number"
                step="0.1"
                value={targetPmv}
                onChange={(e) => setTargetPmv(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-white font-mono focus:border-cyan-500 outline-none"
              />
              <span className="text-[10px] text-slate-500">0.0 = Neutral thermal comfort</span>
            </div>

            <div className="space-y-1.5">
              <label className="text-slate-300 font-medium">Acceptable PMV Tolerance (±)</label>
              <input
                type="number"
                step="0.1"
                value={pmvTolerance}
                onChange={(e) => setPmvTolerance(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-white font-mono focus:border-cyan-500 outline-none"
              />
              <span className="text-[10px] text-slate-500">ASHRAE 55 standard is ±0.5</span>
            </div>
          </div>
        </div>

        {/* Section 3: LLM Cognitive Engine Settings */}
        <div className="bg-slate-950/60 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
          <h3 className="text-sm font-bold text-white flex items-center gap-2 border-b border-slate-800 pb-3">
            <Cpu size={18} className="text-purple-400" /> LLM Reasoning Engine Configuration
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div className="space-y-1.5">
              <label className="text-slate-300 font-medium">Ollama Model Selection</label>
              <select
                value={llmModel}
                onChange={(e) => setLlmModel(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-white font-mono focus:border-purple-500 outline-none"
              >
                <option value="qwen2.5:7b">Qwen 2.5 7B (Recommended)</option>
                <option value="llama3.1:8b">Llama 3.1 8B</option>
                <option value="qwen2.5:3b">Qwen 2.5 3B (Fast)</option>
              </select>
              <span className="text-[10px] text-slate-500">Local inference model on http://ollama:11434</span>
            </div>

            <div className="space-y-1.5">
              <label className="text-slate-300 font-medium">Agent Decision Stride (Timesteps)</label>
              <input
                type="number"
                value={decisionInterval}
                onChange={(e) => setDecisionInterval(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-white font-mono focus:border-purple-500 outline-none"
              />
              <span className="text-[10px] text-slate-500">Trigger AI decision every N simulation steps</span>
            </div>
          </div>
        </div>

        {/* Save Button */}
        <div className="flex justify-end">
          <button
            type="submit"
            className="px-6 py-3 bg-emerald-600 hover:bg-emerald-500 text-white font-bold rounded-xl text-xs flex items-center gap-2 shadow-lg transition-all"
          >
            <Save size={16} /> Save Platform Settings
          </button>
        </div>
      </form>
    </div>
  )
}

export default SettingsPage
