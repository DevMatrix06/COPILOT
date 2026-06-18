import { useEffect, useState } from 'react'
import { api } from '../api'
import MetricCards from './MetricCards'

export default function Dashboard({ onNavigate }) {
  const [stats, setStats] = useState(null)
  const [metrics, setMetrics] = useState(null)
  const [report, setReport] = useState(null)
  const [usage, setUsage] = useState(null)
  const [scoops, setScoops] = useState([])
  const [codeReqs, setCodeReqs] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.getPaperStats(),
      api.getLatestMetrics(),
      api.getLatestReport(),
      api.getApiUsage(),
      api.getPapers({ scoop_only: true, limit: 3 }),
      api.getCodeRequests(),
    ]).then(([s, m, r, u, sc, cr]) => {
      setStats(s)
      setMetrics(m)
      setReport(r)
      setUsage(u)
      setScoops(sc?.papers ?? [])
      setCodeReqs((cr ?? []).slice(0, 5))
      setLoading(false)
    }).catch(() => setLoading(false))
  }, [])

  if (loading) return <div className="text-gray-500 mt-10 text-center">Loading dashboard…</div>

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4 text-white">Dashboard</h1>
      <MetricCards stats={stats} metrics={metrics} report={report} usage={usage} />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Scoop alerts */}
        <section className="card">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-semibold text-red-400">⚠ Scoop Alerts</h2>
            <button className="text-xs text-indigo-400 hover:underline" onClick={() => onNavigate('papers')}>
              View all papers →
            </button>
          </div>
          {scoops.length === 0 ? (
            <p className="text-gray-500 text-sm">No scoop alerts right now.</p>
          ) : (
            <ul className="space-y-2">
              {scoops.map((p) => (
                <li key={p.id} className="bg-gray-800 rounded-lg p-3">
                  <a href={p.url} target="_blank" rel="noreferrer" className="text-sm font-medium text-indigo-300 hover:underline">
                    {p.title}
                  </a>
                  <p className="text-xs text-red-400 mt-0.5">{p.scoop_reason}</p>
                  <p className="text-xs text-gray-500 mt-0.5">Relevance: {p.relevance_score?.toFixed(2)} · {p.published_date}</p>
                </li>
              ))}
            </ul>
          )}
        </section>

        {/* Latest progress */}
        <section className="card">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-semibold text-indigo-300">Progress Snapshot</h2>
            <button className="text-xs text-indigo-400 hover:underline" onClick={() => onNavigate('progress')}>
              Full report →
            </button>
          </div>
          {!report ? (
            <p className="text-gray-500 text-sm">No progress report yet.</p>
          ) : (
            <div className="space-y-2">
              <div className="flex items-center gap-2 mb-2">
                <StatusBadge status={report.overall_status} />
                <span className="text-xs text-gray-500">{report.created_at?.slice(0, 10)}</span>
              </div>
              {report.milestone_statuses &&
                Object.entries(report.milestone_statuses).map(([k, v]) => (
                  <div key={k} className="flex items-center justify-between text-sm">
                    <span className="text-gray-300 capitalize">{k.replace(/_/g, ' ')}</span>
                    <StatusBadge status={v} />
                  </div>
                ))}
            </div>
          )}
        </section>

        {/* Pending code requests */}
        <section className="card lg:col-span-2">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-semibold text-purple-300">Pending Code Requests</h2>
            <button className="text-xs text-indigo-400 hover:underline" onClick={() => onNavigate('code')}>
              Code agent →
            </button>
          </div>
          {codeReqs.length === 0 ? (
            <p className="text-gray-500 text-sm">No code requests.</p>
          ) : (
            <table className="w-full text-sm">
              <thead>
                <tr className="text-gray-500 text-xs border-b border-gray-800">
                  <th className="text-left py-1 pr-4">#</th>
                  <th className="text-left py-1 pr-4">Description</th>
                  <th className="text-left py-1 pr-4">Status</th>
                  <th className="text-left py-1">PR</th>
                </tr>
              </thead>
              <tbody>
                {codeReqs.map((r) => (
                  <tr key={r.id} className="border-b border-gray-800 last:border-0">
                    <td className="py-2 pr-4 text-gray-500">{r.id}</td>
                    <td className="py-2 pr-4 text-gray-200 max-w-xs truncate">{r.description}</td>
                    <td className="py-2 pr-4"><StatusBadge status={r.status} /></td>
                    <td className="py-2">
                      {r.pr_url ? (
                        <a href={r.pr_url} target="_blank" rel="noreferrer" className="text-indigo-400 hover:underline text-xs">
                          #{r.pr_number}
                        </a>
                      ) : '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      </div>
    </div>
  )
}

function StatusBadge({ status }) {
  const map = {
    on_track: 'badge-green',
    complete: 'badge-green',
    success: 'badge-green',
    drifting: 'badge-yellow',
    running: 'badge-yellow',
    approved: 'badge-yellow',
    blocked: 'badge-red',
    failed: 'badge-red',
    not_started: 'badge-gray',
    pending: 'badge-gray',
  }
  const cls = map[status] ?? 'badge-gray'
  return <span className={cls}>{status?.replace(/_/g, ' ')}</span>
}
