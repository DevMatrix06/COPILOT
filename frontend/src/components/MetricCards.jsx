export default function MetricCards({ stats, metrics, report, usage }) {
  const scoops = stats?.scoop_alerts ?? 0
  const unread = stats?.unread ?? 0

  const universalityScore =
    metrics?.universality_score?.value ?? '—'

  const overallStatus = report?.overall_status ?? 'unknown'
  const statusColor = {
    on_track: 'text-green-400',
    drifting: 'text-yellow-400',
    blocked: 'text-red-400',
    unknown: 'text-gray-400',
  }[overallStatus] ?? 'text-gray-400'

  const milestones = report?.milestone_statuses
    ? Object.values(report.milestone_statuses)
    : []
  const done = milestones.filter((s) => s === 'complete').length
  const milestonePct = milestones.length
    ? Math.round((done / milestones.length) * 100)
    : 0

  const todayCalls = usage?.today?.gemini_calls ?? '—'
  const limit = usage?.limits?.daily_limit ?? 1400
  const warnAt = usage?.limits?.warn_at ?? 1200
  const usagePct = typeof todayCalls === 'number' ? Math.round((todayCalls / limit) * 100) : 0
  const usageColor =
    todayCalls >= warnAt ? 'text-red-400' : todayCalls > warnAt * 0.7 ? 'text-yellow-400' : 'text-green-400'

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
      <Card
        label="Project Status"
        value={overallStatus.replace('_', ' ')}
        valueClass={`capitalize font-bold text-xl ${statusColor}`}
        sub="from last report"
      />
      <Card
        label="Milestones"
        value={`${milestonePct}%`}
        valueClass="font-bold text-xl text-indigo-400"
        sub={`${done} / ${milestones.length} complete`}
      />
      <Card
        label="Best Universality"
        value={universalityScore === '—' ? '—' : Number(universalityScore).toFixed(3)}
        valueClass="font-bold text-xl text-purple-400"
        sub="universality_score"
      />
      <Card
        label="Scoop Alerts"
        value={scoops}
        valueClass={`font-bold text-xl ${scoops > 0 ? 'text-red-400' : 'text-green-400'}`}
        sub={`${unread} papers unread · API ${todayCalls}/${limit}`}
        subClass={usageColor}
      />
    </div>
  )
}

function Card({ label, value, valueClass, sub, subClass = 'text-gray-500' }) {
  return (
    <div className="card flex flex-col gap-1">
      <span className="text-xs text-gray-500 uppercase tracking-wider">{label}</span>
      <span className={valueClass}>{value}</span>
      <span className={`text-xs ${subClass}`}>{sub}</span>
    </div>
  )
}
