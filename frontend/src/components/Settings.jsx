import { useEffect, useState } from 'react'
import { api } from '../api'

export default function Settings() {
  const [keywords, setKeywords] = useState({ arxiv: [], semantic_scholar: [] })
  const [usage, setUsage] = useState(null)
  const [logs, setLogs] = useState([])
  const [saving, setSaving] = useState(false)
  const [toast, setToast] = useState(null)
  const [tab, setTab] = useState('keywords')

  useEffect(() => {
    api.getSettings().then((s) => setKeywords(s.keywords ?? { arxiv: [], semantic_scholar: [] }))
    api.getApiUsage().then(setUsage)
    api.getGeminiLogs().then(setLogs)
  }, [])

  const saveKeywords = async () => {
    setSaving(true)
    try {
      await api.updateKeywords(keywords)
      setToast('Keywords saved!')
    } catch (e) {
      setToast(`Error: ${e.message}`)
    }
    setSaving(false)
    setTimeout(() => setToast(null), 4000)
  }

  const pct = usage ? Math.round((usage.today.gemini_calls / usage.limits.daily_limit) * 100) : 0

  return (
    <div>
      {toast && (
        <div className="fixed top-4 right-4 bg-indigo-700 text-white px-4 py-2 rounded-lg shadow-lg text-sm z-50">
          {toast}
        </div>
      )}
      <h1 className="text-2xl font-bold mb-4">Settings</h1>

      <div className="flex gap-2 mb-4">
        {['keywords', 'api_usage', 'audit_log'].map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`btn text-sm ${tab === t ? 'bg-indigo-700 text-white' : 'btn-ghost'}`}
          >
            {t.replace('_', ' ')}
          </button>
        ))}
      </div>

      {tab === 'keywords' && (
        <div className="card">
          <h2 className="font-semibold text-indigo-300 mb-3">Search Keywords</h2>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <KeywordEditor
              label="arXiv Keywords"
              items={keywords.arxiv ?? []}
              onChange={(v) => setKeywords((k) => ({ ...k, arxiv: v }))}
            />
            <KeywordEditor
              label="Semantic Scholar Keywords"
              items={keywords.semantic_scholar ?? []}
              onChange={(v) => setKeywords((k) => ({ ...k, semantic_scholar: v }))}
            />
          </div>
          <button onClick={saveKeywords} disabled={saving} className="btn-primary mt-4">
            {saving ? 'Saving…' : 'Save Keywords'}
          </button>
        </div>
      )}

      {tab === 'api_usage' && usage && (
        <div className="card">
          <h2 className="font-semibold text-indigo-300 mb-3">Gemini API Usage</h2>
          <div className="mb-4">
            <div className="flex justify-between text-sm mb-1">
              <span className="text-gray-400">Today ({usage.today.date})</span>
              <span className={pct >= 85 ? 'text-red-400' : pct >= 60 ? 'text-yellow-400' : 'text-green-400'}>
                {usage.today.gemini_calls} / {usage.limits.daily_limit} ({pct}%)
              </span>
            </div>
            <div className="w-full bg-gray-800 rounded-full h-2">
              <div
                className={`h-2 rounded-full transition-all ${pct >= 85 ? 'bg-red-500' : pct >= 60 ? 'bg-yellow-500' : 'bg-green-500'}`}
                style={{ width: `${Math.min(pct, 100)}%` }}
              />
            </div>
            <p className="text-xs text-gray-500 mt-1">Warning threshold: {usage.limits.warn_at} calls</p>
          </div>
          <h3 className="text-sm text-gray-400 mb-2">Last 7 Days</h3>
          <div className="space-y-1">
            {usage.history.map((h) => {
              const p = Math.round((h.gemini_calls / usage.limits.daily_limit) * 100)
              return (
                <div key={h.date} className="flex items-center gap-3">
                  <span className="text-xs text-gray-500 w-24">{h.date}</span>
                  <div className="flex-1 bg-gray-800 rounded-full h-1.5">
                    <div className="h-1.5 rounded-full bg-indigo-600" style={{ width: `${Math.min(p, 100)}%` }} />
                  </div>
                  <span className="text-xs text-gray-400 w-8 text-right">{h.gemini_calls}</span>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {tab === 'audit_log' && (
        <div className="card">
          <h2 className="font-semibold text-indigo-300 mb-3">Gemini Audit Log</h2>
          <p className="text-xs text-gray-500 mb-3">Every Gemini output that drove an action is stored here.</p>
          {logs.length === 0 ? (
            <p className="text-gray-500 text-sm">No Gemini calls logged yet.</p>
          ) : (
            <div className="space-y-3">
              {logs.map((l) => (
                <div key={l.id} className="bg-gray-800 rounded-lg p-3">
                  <div className="flex items-center gap-2 mb-1 flex-wrap">
                    <span className="badge badge-blue">{l.task}</span>
                    <span className="text-xs text-gray-500">{l.created_at?.slice(0, 16).replace('T', ' ')} UTC</span>
                    {l.tokens_in && (
                      <span className="text-xs text-gray-600">↑{l.tokens_in} ↓{l.tokens_out}</span>
                    )}
                  </div>
                  <p className="text-xs text-gray-400 font-mono line-clamp-2">{l.prompt_preview}</p>
                  <p className="text-xs text-gray-300 mt-1 line-clamp-3">{l.response}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function KeywordEditor({ label, items, onChange }) {
  const [draft, setDraft] = useState('')

  const add = () => {
    const v = draft.trim()
    if (v && !items.includes(v)) {
      onChange([...items, v])
      setDraft('')
    }
  }

  return (
    <div>
      <label className="block text-sm text-gray-300 mb-2">{label}</label>
      <div className="flex flex-wrap gap-1 mb-2 min-h-8">
        {items.map((kw) => (
          <span key={kw} className="badge badge-blue flex items-center gap-1">
            {kw}
            <button onClick={() => onChange(items.filter((k) => k !== kw))} className="hover:text-red-400 ml-1">×</button>
          </span>
        ))}
      </div>
      <div className="flex gap-2">
        <input
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), add())}
          className="flex-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-sm"
          placeholder="Add keyword…"
        />
        <button onClick={add} className="btn-ghost text-xs">Add</button>
      </div>
    </div>
  )
}
