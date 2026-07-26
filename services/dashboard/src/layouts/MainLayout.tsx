import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useAuthStore } from '../store/useAuthStore'
import { useDashboardStore } from '../store/useDashboardStore'
import {
  LayoutDashboard,
  Activity,
  Sliders,
  BarChart3,
  BrainCircuit,
  AlertTriangle,
  FileText,
  Settings,
  LogOut,
  Wifi,
  WifiOff,
} from 'lucide-react'

interface MainLayoutProps {
  children: React.ReactNode
}

export const MainLayout: React.FC<MainLayoutProps> = ({ children }) => {
  const location = useLocation()
  const { username, role, logout } = useAuthStore()
  const { simulationStatus, wsConnected } = useDashboardStore()

  const navItems = [
    { label: 'Overview', path: '/', icon: <LayoutDashboard size={18} /> },
    { label: 'Live Telemetry', path: '/monitoring', icon: <Activity size={18} /> },
    { label: 'Simulation Controls', path: '/simulation', icon: <Sliders size={18} /> },
    { label: 'Analytics', path: '/analytics', icon: <BarChart3 size={18} /> },
    { label: 'AI Decision Center', path: '/decisions', icon: <BrainCircuit size={18} /> },
    { label: 'Alerts', path: '/alerts', icon: <AlertTriangle size={18} /> },
    { label: 'Reports', path: '/reports', icon: <FileText size={18} /> },
    { label: 'Settings', path: '/settings', icon: <Settings size={18} /> },
  ]

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 flex flex-col font-sans">
      {/* Topbar */}
      <header className="h-16 bg-slate-950 border-b border-slate-800 px-6 flex justify-between items-center sticky top-0 z-50 shadow-md">
        <div className="flex items-center gap-3">
          <div className="bg-emerald-500/10 p-2 rounded-lg border border-emerald-500/20 text-emerald-400">
            <Activity size={22} />
          </div>
          <div>
            <h1 className="text-base font-bold tracking-tight text-white leading-none">
              Eco-Loop Platform
            </h1>
            <span className="text-[10px] text-slate-400 font-mono">Physical AI Building Optimization</span>
          </div>
        </div>

        <div className="flex items-center gap-4">
          {/* Status Badge */}
          <div className="flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-slate-900 border border-slate-800">
            <span
              className={`w-2 h-2 rounded-full ${
                simulationStatus === 'RUNNING'
                  ? 'bg-emerald-400 animate-pulse'
                  : simulationStatus === 'PAUSED'
                  ? 'bg-amber-400'
                  : 'bg-slate-500'
              }`}
            />
            <span className="text-slate-300 font-mono text-[11px]">SIM: {simulationStatus}</span>
          </div>

          {/* WebSocket Live Stream Indicator */}
          <div className="flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono bg-slate-900 border border-slate-800 text-slate-400">
            {wsConnected ? (
              <>
                <Wifi size={14} className="text-emerald-400" />
                <span className="text-emerald-400">STREAMING</span>
              </>
            ) : (
              <>
                <WifiOff size={14} className="text-slate-500" />
                <span>OFFLINE</span>
              </>
            )}
          </div>

          {/* User Profile & Logout */}
          <div className="flex items-center gap-3 pl-4 border-l border-slate-800">
            <div className="text-right">
              <div className="text-xs font-semibold text-slate-200">{username}</div>
              <div className="text-[10px] text-emerald-400 font-mono">{role}</div>
            </div>
            <button
              onClick={logout}
              className="p-2 text-slate-400 hover:text-rose-400 hover:bg-slate-900 rounded-lg transition-colors"
              title="Logout"
            >
              <LogOut size={18} />
            </button>
          </div>
        </div>
      </header>

      <div className="flex flex-1">
        {/* Left Sidebar */}
        <aside className="w-64 bg-slate-950/80 border-r border-slate-800 p-4 flex flex-col justify-between shrink-0">
          <nav className="space-y-1">
            {navItems.map((item) => {
              const isActive = location.pathname === item.path
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all ${
                    isActive
                      ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 font-semibold shadow-sm'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/60'
                  }`}
                >
                  {item.icon}
                  <span>{item.label}</span>
                </Link>
              )
            })}
          </nav>

          <div className="pt-4 border-t border-slate-800/80 text-[11px] text-slate-500 font-mono text-center">
            Gateway: <span className="text-slate-400">:8000</span> | Version 1.0.0
          </div>
        </aside>

        {/* Main Content Area */}
        <main className="flex-1 p-8 overflow-y-auto bg-slate-900">{children}</main>
      </div>
    </div>
  )
}
