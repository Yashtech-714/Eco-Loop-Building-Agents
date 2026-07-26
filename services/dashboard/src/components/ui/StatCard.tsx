import React from 'react'

interface StatCardProps {
  title: string
  value: string | number
  unit?: string
  subtitle?: string
  trend?: string
  trendType?: 'positive' | 'negative' | 'neutral'
  icon?: React.ReactNode
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  unit,
  subtitle,
  trend,
  trendType = 'neutral',
  icon,
}) => {
  return (
    <div className="bg-slate-950/60 border border-slate-800/80 rounded-xl p-5 shadow-lg backdrop-blur flex flex-col justify-between hover:border-slate-700 transition-all">
      <div className="flex justify-between items-start">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
          {title}
        </span>
        {icon && <div className="text-emerald-400 text-lg">{icon}</div>}
      </div>

      <div className="my-2 flex items-baseline gap-1">
        <span className="text-3xl font-bold tracking-tight text-white">{value}</span>
        {unit && <span className="text-sm text-slate-400 font-medium">{unit}</span>}
      </div>

      <div className="flex justify-between items-center text-xs">
        {subtitle && <span className="text-slate-500">{subtitle}</span>}
        {trend && (
          <span
            className={`font-semibold ${
              trendType === 'positive'
                ? 'text-emerald-400'
                : trendType === 'negative'
                ? 'text-rose-400'
                : 'text-slate-400'
            }`}
          >
            {trend}
          </span>
        )}
      </div>
    </div>
  )
}
