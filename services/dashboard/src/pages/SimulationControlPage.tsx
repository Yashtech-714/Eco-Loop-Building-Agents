import React, { useEffect, useState } from 'react'
import { useDashboardStore } from '../store/useDashboardStore'
import { apiService } from '../services/api'
import { Play, Square, Pause, RotateCcw, Sliders, CheckCircle, AlertCircle } from 'lucide-react'

export const SimulationControlPage: React.FC = () => {
  const { simulationStatus, currentTimestep, totalEnergyKwh, fetchUnifiedDashboard } = useDashboardStore()
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [isError, setIsError] = useState(false)

  useEffect(() => {
    fetchUnifiedDashboard()
  }, [fetchUnifiedDashboard])

  const handleAction = async (actionFn: () => Promise<any>, successMsg: string, failMsg: string) => {
    setLoading(true)
    setMessage('')
    setIsError(false)
    try {
      await actionFn()
      setMessage(successMsg)
      await fetchUnifiedDashboard()
    } catch (e: any) {
      setIsError(true)
      const errDetail = e.response?.data?.detail || e.response?.data?.message || e.message
      if (errDetail && typeof errDetail === 'string' && errDetail.toLowerCase().includes('already running')) {
        setMessage('Simulation is already running.')
      } else if (errDetail && typeof errDetail === 'string') {
        setMessage(errDetail)
      } else {
        setMessage(failMsg)
      }
      await fetchUnifiedDashboard()
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-4xl space-y-6">
      <div className="space-y-1">
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Sliders size={22} className="text-emerald-400" /> Simulation Control Panel
        </h2>
        <p className="text-xs text-slate-400">
          Manage EnergyPlus digital twin simulation lifecycle (Start, Stop, Pause, Resume, Restart).
        </p>
      </div>

      {message && (
        <div
          className={`p-4 rounded-xl text-xs font-medium flex items-center gap-2 border ${
            isError
              ? 'bg-rose-500/10 border-rose-500/20 text-rose-400'
              : 'bg-emerald-500/10 border-emerald-500/20 text-emerald-400'
          }`}
        >
          {isError ? <AlertCircle size={16} /> : <CheckCircle size={16} />}
          <span>{message}</span>
        </div>
      )}

      {/* Controls Card */}
      <div className="bg-slate-950/60 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-6">
        <div className="flex flex-wrap justify-between items-center pb-4 border-b border-slate-800 gap-4">
          <div>
            <div className="text-xs text-slate-400 font-semibold uppercase tracking-wider">
              Current Simulation Engine Status
            </div>
            <div className="flex items-center gap-3 mt-1">
              <span className="text-2xl font-bold text-white font-mono">{simulationStatus}</span>
              <span className="text-xs font-mono text-emerald-400 font-semibold bg-emerald-500/10 border border-emerald-500/20 px-2.5 py-1 rounded-lg">
                Step: {currentTimestep}
              </span>
            </div>
          </div>

          <div className="flex flex-wrap gap-3">
            {simulationStatus === 'IDLE' || simulationStatus === 'COMPLETED' || simulationStatus === 'ERROR' ? (
              <button
                onClick={() =>
                  handleAction(
                    () => apiService.startSimulation(),
                    'Simulation started successfully.',
                    'Failed to start simulation.'
                  )
                }
                disabled={loading}
                className="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white font-semibold rounded-xl text-xs flex items-center gap-2 shadow-lg transition-all disabled:opacity-50"
              >
                <Play size={16} /> Start Simulation
              </button>
            ) : null}

            {simulationStatus === 'RUNNING' ? (
              <>
                <button
                  onClick={() =>
                    handleAction(
                      () => apiService.pauseSimulation(),
                      'Simulation paused successfully.',
                      'Failed to pause simulation.'
                    )
                  }
                  disabled={loading}
                  className="px-5 py-2.5 bg-amber-600 hover:bg-amber-500 text-white font-semibold rounded-xl text-xs flex items-center gap-2 shadow-lg transition-all disabled:opacity-50"
                >
                  <Pause size={16} /> Pause
                </button>
                <button
                  onClick={() =>
                    handleAction(
                      () => apiService.stopSimulation(),
                      'Simulation stopped successfully.',
                      'Failed to stop simulation.'
                    )
                  }
                  disabled={loading}
                  className="px-5 py-2.5 bg-rose-600 hover:bg-rose-500 text-white font-semibold rounded-xl text-xs flex items-center gap-2 shadow-lg transition-all disabled:opacity-50"
                >
                  <Square size={16} /> Stop
                </button>
              </>
            ) : null}

            {simulationStatus === 'PAUSED' ? (
              <>
                <button
                  onClick={() =>
                    handleAction(
                      () => apiService.resumeSimulation(),
                      'Simulation resumed successfully.',
                      'Failed to resume simulation.'
                    )
                  }
                  disabled={loading}
                  className="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white font-semibold rounded-xl text-xs flex items-center gap-2 shadow-lg transition-all disabled:opacity-50"
                >
                  <Play size={16} /> Resume
                </button>
                <button
                  onClick={() =>
                    handleAction(
                      () => apiService.stopSimulation(),
                      'Simulation stopped successfully.',
                      'Failed to stop simulation.'
                    )
                  }
                  disabled={loading}
                  className="px-5 py-2.5 bg-rose-600 hover:bg-rose-500 text-white font-semibold rounded-xl text-xs flex items-center gap-2 shadow-lg transition-all disabled:opacity-50"
                >
                  <Square size={16} /> Stop
                </button>
              </>
            ) : null}

            <button
              onClick={() =>
                handleAction(
                  () => apiService.restartSimulation(),
                  'Simulation restarted successfully.',
                  'Failed to restart simulation.'
                )
              }
              disabled={loading}
              className="px-4 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 font-semibold rounded-xl text-xs flex items-center gap-2 shadow transition-all disabled:opacity-50"
            >
              <RotateCcw size={16} /> Restart
            </button>
          </div>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-xs font-mono text-slate-400">
          <div className="bg-slate-900 p-3 rounded-xl border border-slate-800">
            <div className="text-[10px] text-slate-500">IDF Model File</div>
            <div className="text-slate-200 font-bold mt-1 truncate">/app/idf/building.idf</div>
          </div>
          <div className="bg-slate-900 p-3 rounded-xl border border-slate-800">
            <div className="text-[10px] text-slate-500">EPW Weather File</div>
            <div className="text-slate-200 font-bold mt-1 truncate">climate.epw</div>
          </div>
          <div className="bg-slate-900 p-3 rounded-xl border border-slate-800">
            <div className="text-[10px] text-slate-500">Timestep Frequency</div>
            <div className="text-slate-200 font-bold mt-1">4 / hr (15 min)</div>
          </div>
          <div className="bg-slate-900 p-3 rounded-xl border border-slate-800">
            <div className="text-[10px] text-slate-500">Control Mode</div>
            <div className="text-emerald-400 font-bold mt-1">AI_OPTIMIZED</div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default SimulationControlPage
