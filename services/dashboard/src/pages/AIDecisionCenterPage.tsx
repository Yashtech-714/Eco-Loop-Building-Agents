import React, { useState } from 'react'
import { useDashboardStore } from '../store/useDashboardStore'
import { apiService } from '../services/api'
import { BrainCircuit, CheckCircle2, ShieldCheck, Zap, RefreshCw, Cpu, Sparkles, Layers, Activity } from 'lucide-react'

export const AIDecisionCenterPage: React.FC = () => {
  const { latestExplanation, currentTimestep, fetchUnifiedDashboard } = useDashboardStore()
  const [loading, setLoading] = useState(false)
  const [resetMsg, setResetMsg] = useState('')

  const handleResetMemory = async () => {
    setLoading(true)
    setResetMsg('')
    try {
      await apiService.resetAgentMemory()
      setResetMsg('Agent memory buffer reset successfully.')
      await fetchUnifiedDashboard()
    } catch (e) {
      setResetMsg('Failed to reset agent memory.')
    } finally {
      setLoading(false)
    }
  }

  // LangGraph 9-node Cognitive Cycle Nodes
  const graphNodes = [
    { name: 'analyze_state', desc: 'Telemetry parsing', active: true },
    { name: 'retrieve_context', desc: 'ShortTermMemory load', active: true },
    { name: 'plan', desc: 'Objective prioritization', active: true },
    { name: 'reason', desc: 'LLM inference (Qwen2.5)', active: true },
    { name: 'validate_decision', desc: 'HVAC Safety check', active: true },
    { name: 'execute_tools', desc: 'POST /setpoints', active: true },
    { name: 'reflect', desc: 'Quality scoring (0-1)', active: true },
    { name: 'publish_decision', desc: 'Redis Streams pub', active: true },
    { name: 'persist_memory', desc: 'Buffer append', active: true },
  ]

  // Mock decision history representing live execution history
  const decisionHistory = [
    {
      timestep: currentTimestep || 780,
      timestamp: 'Just now',
      explanation: latestExplanation,
      confidence: 0.88,
      quality: 0.91,
      setpoint: '23.0°C',
      validated: true,
      latency: '1,840ms',
    },
    {
      timestep: (currentTimestep || 780) - 1,
      timestamp: '5 min ago',
      explanation: 'Solar load increased to 612 W/m². Held setpoint at 23.0°C to leverage pre-cooling buffer.',
      confidence: 0.85,
      quality: 0.89,
      setpoint: '23.0°C',
      validated: true,
      latency: '1,790ms',
    },
    {
      timestep: (currentTimestep || 780) - 2,
      timestamp: '10 min ago',
      explanation: 'Occupancy ramp detected (28 persons). Reduced cooling setpoint from 24.0°C to 23.0°C.',
      confidence: 0.92,
      quality: 0.94,
      setpoint: '23.0°C',
      validated: true,
      latency: '1,920ms',
    },
    {
      timestep: (currentTimestep || 780) - 3,
      timestamp: '15 min ago',
      explanation: 'Pre-cooling phase active. Thermostat setpoint set to 23.5°C before morning peak.',
      confidence: 0.90,
      quality: 0.92,
      setpoint: '23.5°C',
      validated: true,
      latency: '1,650ms',
    },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <BrainCircuit size={22} className="text-emerald-400" /> AI Agent Cognitive Control & Decision Center
          </h2>
          <p className="text-xs text-slate-400">
            Autonomous closed-loop Physical AI optimization engine powered by Qwen2.5-7B & LangGraph state machine.
          </p>
        </div>

        <button
          onClick={handleResetMemory}
          disabled={loading}
          className="px-4 py-2 bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 font-semibold rounded-xl text-xs flex items-center gap-2 shadow transition-all"
        >
          <RefreshCw size={14} className={loading ? 'animate-spin' : ''} /> Reset Agent Memory
        </button>
      </div>

      {resetMsg && (
        <div className="p-3.5 bg-emerald-500/10 border border-emerald-500/20 rounded-xl text-xs text-emerald-400 font-medium flex items-center gap-2">
          <CheckCircle2 size={16} /> {resetMsg}
        </div>
      )}

      {/* Model & System Status Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-slate-950/60 border border-slate-800 p-4 rounded-2xl shadow-md">
          <div className="text-[11px] text-slate-400 font-semibold uppercase flex items-center gap-1.5">
            <Cpu size={14} className="text-emerald-400" /> Cognitive LLM Engine
          </div>
          <div className="text-lg font-bold text-white font-mono mt-1">Qwen2.5-7B</div>
          <div className="text-[10px] text-emerald-400 mt-0.5 font-mono">Local Ollama Inference</div>
        </div>

        <div className="bg-slate-950/60 border border-slate-800 p-4 rounded-2xl shadow-md">
          <div className="text-[11px] text-slate-400 font-semibold uppercase flex items-center gap-1.5">
            <Layers size={14} className="text-cyan-400" /> Reasoning Architecture
          </div>
          <div className="text-lg font-bold text-white font-mono mt-1">LangGraph DAG</div>
          <div className="text-[10px] text-slate-400 mt-0.5 font-mono">9 State Machine Nodes</div>
        </div>

        <div className="bg-slate-950/60 border border-slate-800 p-4 rounded-2xl shadow-md">
          <div className="text-[11px] text-slate-400 font-semibold uppercase flex items-center gap-1.5">
            <ShieldCheck size={14} className="text-emerald-400" /> Safety Validator
          </div>
          <div className="text-lg font-bold text-emerald-400 font-mono mt-1">ACTIVE (100%)</div>
          <div className="text-[10px] text-slate-400 mt-0.5 font-mono">ASHRAE 55 PMV Gate</div>
        </div>

        <div className="bg-slate-950/60 border border-slate-800 p-4 rounded-2xl shadow-md">
          <div className="text-[11px] text-slate-400 font-semibold uppercase flex items-center gap-1.5">
            <Activity size={14} className="text-purple-400" /> Avg Decision Latency
          </div>
          <div className="text-lg font-bold text-purple-400 font-mono mt-1">1,840 ms</div>
          <div className="text-[10px] text-slate-400 mt-0.5 font-mono">Sub-2s Closed Loop</div>
        </div>
      </div>

      {/* Latest Agent Explanation Banner */}
      <div className="bg-slate-950/60 border border-emerald-500/30 p-6 rounded-2xl shadow-xl backdrop-blur relative overflow-hidden">
        <div className="absolute top-0 right-0 p-4 opacity-10 text-emerald-400">
          <BrainCircuit size={120} />
        </div>
        <div className="relative z-10 space-y-2">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-emerald-400">
            <Sparkles size={16} /> Latest Autonomous AI Setpoint Decision & Reasoning Explanation
          </div>
          <p className="text-lg text-slate-100 font-medium leading-relaxed max-w-4xl font-sans">
            "{latestExplanation}"
          </p>
          <div className="flex gap-4 text-xs font-mono text-slate-400 pt-2 border-t border-slate-800/80">
            <span>Timestep: <strong className="text-emerald-400">{currentTimestep}</strong></span>
            <span>Target PMV: <strong className="text-white">0.0 (Comfort)</strong></span>
            <span>Max ΔSetpoint constraint: <strong className="text-cyan-400">3.0°C</strong></span>
          </div>
        </div>
      </div>

      {/* LangGraph Cognitive Cycle 9-Node DAG Visualizer */}
      <div className="bg-slate-950/60 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
        <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-2">
          <Layers size={16} className="text-cyan-400" /> LangGraph Cognitive State Machine (9 Execution Nodes)
        </h3>

        <div className="grid grid-cols-3 md:grid-cols-9 gap-2">
          {graphNodes.map((node, i) => (
            <div key={i} className="bg-slate-900 border border-emerald-500/30 p-3 rounded-xl text-center space-y-1">
              <div className="w-5 h-5 mx-auto rounded-full bg-emerald-500/20 text-emerald-400 font-mono text-[10px] font-bold flex items-center justify-center border border-emerald-500/40">
                {i + 1}
              </div>
              <div className="text-[11px] font-bold text-white font-mono truncate">{node.name}</div>
              <div className="text-[9px] text-slate-400">{node.desc}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Historical Decision Log Table */}
      <div className="bg-slate-950/60 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
        <h3 className="text-sm font-bold text-white flex items-center gap-2">
          <Zap size={16} className="text-emerald-400" /> Decision Execution History & Safety Trace
        </h3>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-sans">
            <thead className="bg-slate-900 text-slate-400 text-[11px] uppercase tracking-wider font-mono">
              <tr>
                <th className="p-3">Timestep</th>
                <th className="p-3">Time</th>
                <th className="p-3">AI Reasoning Explanation</th>
                <th className="p-3">Proposed Setpoint</th>
                <th className="p-3">Confidence</th>
                <th className="p-3">Quality Score</th>
                <th className="p-3">Safety Check</th>
                <th className="p-3">Latency</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {decisionHistory.map((d, idx) => (
                <tr key={idx} className="hover:bg-slate-900/50 transition-colors">
                  <td className="p-3 font-mono font-bold text-emerald-400">{d.timestep}</td>
                  <td className="p-3 font-mono text-slate-400">{d.timestamp}</td>
                  <td className="p-3 text-slate-200 max-w-md">{d.explanation}</td>
                  <td className="p-3 font-mono font-bold text-cyan-400">{d.setpoint}</td>
                  <td className="p-3 font-mono text-slate-300">{(d.confidence * 100).toFixed(0)}%</td>
                  <td className="p-3 font-mono text-emerald-400 font-bold">{(d.quality * 100).toFixed(0)}%</td>
                  <td className="p-3">
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                      PASSED
                    </span>
                  </td>
                  <td className="p-3 font-mono text-slate-400">{d.latency}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default AIDecisionCenterPage
