import { useEffect, useState } from 'react'
import { api } from '../api'

const STATUS_OPTS = ['unread', 'read', 'cite_later', 'irrelevant']

export default function PaperFeed() {
  const [papers, setPapers] = useState([])
  const [total, setTotal] = useState(0)
  const [filter, setFilter] = useState('all')
  const [scoopOnly, setScoopOnly] = useState(false)
  const [loading, setLoading] = useState(true)
  const [scouting, setScouting] = useState(false)

  const load = () => {
    setLoading(true)
    const params = { limit: 50 }
    if (filter !== 'all') params.status = filter
    if (scoopOnly) params.scoop_only = true
    api.getPapers(params).then((data) => {
      setPapers(data.papers ?? [])
      setTotal(data.total ?? 0)
      setLoading(false)
    }).catch(() => setLoading(false))
  }

  useEffect(load, [filter, scoopOnly])

  const updateStatus = async (id, status) => {
    await api.updatePaperStatus(id, status)
    setPapers((prev) => prev.map((p) => p.id === id ? { ...p, status } : p))
  }

  const scout = async () => {
    setScouting(true)
    await api.triggerPaperScout().catch(() => {})
    setScouting(false)
    setTimeout(load, 2000)
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold">Paper Feed <span className="text-gray-500 text-lg font-normal">({total})</span></h1>
        <button onClick={scout} disabled={scouting} className="btn-primary">
          {scouting ? 'Scouting…' : '⟳ Run Scout Now'}
        </button>
      </div>

      <div className="flex items-center gap-3 mb-4 flex-wrap">
        <label className="flex items-center gap-2 text-sm cursor-pointer">
          <input
            type="checkbox"
            checked={scoopOnly}
            onChange={(e) => setScoopOnly(e.target.checked)}
            className="accent-indigo-500"
          />
          <span className="text-red-400">Scoop alerts only</span>
        </label>
        <div className="flex gap-1">
          {['all', ...STATUS_OPTS].map((s) => (
            <button
              key={s}
              onClick={() => setFilter(s)}
              className={`btn text-xs ${filter === s ? 'bg-indigo-700 text-white' : 'btn-ghost'}`}
            >
              {s}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="text-gray-500 text-center mt-10">Loading…</div>
      ) : papers.length === 0 ? (
        <div className="text-gray-500 text-center mt-10">No papers. Click "Run Scout Now" to fetch.</div>
      ) : (
        <div className="space-y-3">
          {papers.map((p) => (
            <PaperCard key={p.id} paper={p} onStatus={updateStatus} />
          ))}
        </div>
      )}
    </div>
  )
}

function PaperCard({ paper: p, onStatus }) {
  const [expanded, setExpanded] = useState(false)

  return (
    <div className={`card ${p.scoop_alert ? 'border-red-700' : ''}`}>
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap mb-1">
            {p.scoop_alert && <span className="badge badge-red">⚠ SCOOP</span>}
            <span className={`badge ${p.source === 'arxiv' ? 'badge-blue' : 'badge-gray'}`}>{p.source}</span>
            {p.relevance_score != null && (
              <span className={`badge ${p.relevance_score >= 0.8 ? 'badge-green' : p.relevance_score >= 0.5 ? 'badge-yellow' : 'badge-gray'}`}>
                {p.relevance_score.toFixed(2)}
              </span>
            )}
            <span className="text-xs text-gray-500">{p.published_date}</span>
          </div>
          <a href={p.url} target="_blank" rel="noreferrer" className="font-medium text-indigo-300 hover:underline text-sm">
            {p.title}
          </a>
          <p className="text-xs text-gray-500 mt-0.5">{p.authors?.split(',').slice(0, 3).join(', ')}</p>
          {p.scoop_reason && <p className="text-xs text-red-400 mt-1">⚠ {p.scoop_reason}</p>}
          {p.summary && <p className="text-xs text-gray-400 mt-1 line-clamp-2">{p.summary}</p>}
          {expanded && (
            <p className="text-xs text-gray-500 mt-2 border-t border-gray-800 pt-2">{p.abstract}</p>
          )}
        </div>
        <div className="flex flex-col gap-1 shrink-0">
          {['read', 'cite_later', 'irrelevant'].map((s) => (
            <button
              key={s}
              onClick={() => onStatus(p.id, p.status === s ? 'unread' : s)}
              className={`btn text-xs ${p.status === s ? 'bg-indigo-700 text-white' : 'btn-ghost'}`}
            >
              {s.replace('_', ' ')}
            </button>
          ))}
          <button onClick={() => setExpanded((v) => !v)} className="btn-ghost text-xs">
            {expanded ? 'Less' : 'Abstract'}
          </button>
        </div>
      </div>
    </div>
  )
}
