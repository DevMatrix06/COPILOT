import { useEffect, useState } from 'react'
import { api } from '../api'

export default function EvalPanel() {
  const [configs, setConfigs] = useState([])
  const [runs, setRuns] = useState([])
  const [latest, setLatest] = useState({})
  const [toast, setToast] = useState(null)
  const [running, setRunning] = useState({})

  // Kaggle upload state
  const [kaggleEvalId, setKaggleEvalId] = useState('')
  const [kaggleBranch, setKaggleBranch] = useState('main')
  const [kagglePR, setKagglePR] = useState('')
  const [kaggleMetrics, setKaggleMetrics] = useState('{}')

  useEffect(() => {
    Promise.all([
      api.getEvalConfigs(),
      api.getEvalRuns(),
      api.getLatestMetrics(),
    ]).then(([c, r, m]) => {
      setConfigs(c)
      setRuns(r)
      setLatest(m)
    })
  }, [])

  const trigger = async (evalId, mode) => {
    if (mode === 'kaggle') {
      setKaggleEvalId(evalId)
      return
    }
    setRunning((v) => ({ ...v, [evalId]: true }))
    try {
      await api.triggerEval({ eval_id: evalId, branch: 'main' })
      setToast(`Eval '${evalId}' started on main branch`)
      setTimeout(() => setToast(null), 5000)
      setTimeout(() => api.getEvalRuns().then(setRuns), 3000)
    } catch (e) {
      setToast(`Error: ${e.message}`)
      setTimeout(() => setToast(null), 5000)
    }
    setRunning((v) => ({ ...v, [evalId]: false }))
  }

  const downloadNotebook = async (evalId) => {
    try {
      const { notebook, filename } = await api.getKaggleNotebook(evalId)
      const blob = new Blob([notebook], { type: 'application/json' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = filename
      a.click()
      URL.revokeObjectURL(url)
    } catch (e) {
      setToast(`Error: ${e.message}`)
      setTimeout(() => setToast(null), 5000)
    }
  }

  const uploadKaggle = async (e) => {
    e.preventDefault()
    try {
      const metrics = JSON.parse(kaggleMetrics)
      await api.uploadKaggleResults({
        eval_id: kaggleEvalId,
        branch: kaggleBranch,
        pr_number: kagglePR ? parseInt(kagglePR) : null,
        metrics,
      })
      setToast('Kaggle results uploaded!')
      setTimeout(() => setToast(null), 5000)
      setKaggleEvalId('')
      api.getEvalRuns().then(setRuns)
      api.getLatestMetrics().then(setLatest)
    } catch (e) {
      setToast(`Error: ${e.message}`)
      setTimeout(() => setToast(null), 5000)
    }
  }

  return (
    <div>
      {toast && (
        <div className="fixed top-4 right-4 bg-indigo-700 text-white px-4 py-2 rounded-lg shadow-lg text-sm z-50">
          {toast}
        </div>
      )}
      <h1 className="text-2xl font-bold mb-4">Eval Runner</h1>

      {/* Eval configs */}
      <div className="card mb-6">
        <h2 className="font-semibold text-indigo-300 mb-3">Configured Evals</h2>
        <div className="space-y-2">
          {configs.map((c) => {
            const lm = latest[c.id]
            return (
              <div key={c.id} className="flex items-center justify-between bg-gray-800 rounded-lg p-3">
                <div>
                  <p className="text-sm font-medium text-gray-200">{c.name}</p>
                  <p className="text-xs text-gray-500">{c.description}</p>
                  {lm && (
                    <p className="text-xs text-purple-400 mt-0.5">
                      Latest: {c.metric_key} = {lm.value ?? '—'} on {lm.branch} ({lm.date?.slice(0,10)})
                    </p>
                  )}
                </div>
                <div className="flex gap-2 shrink-0">
                  {c.mode === 'kaggle' ? (
                    <>
                      <button onClick={() => downloadNotebook(c.id)} className="btn-ghost text-xs">
                        Download Notebook
                      </button>
                      <button onClick={() => setKaggleEvalId(c.id)} className="btn-primary text-xs">
                        Upload Results
                      </button>
                    </>
                  ) : (
                    <button
                      onClick={() => trigger(c.id, c.mode)}
                      disabled={running[c.id]}
                      className="btn-primary text-xs"
                    >
                      {running[c.id] ? 'Running…' : '▶ Run'}
                    </button>
                  )}
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Kaggle results upload */}
      {kaggleEvalId && (
        <div className="card mb-6 border-purple-700">
          <h2 className="font-semibold text-purple-300 mb-3">Upload Kaggle Results — {kaggleEvalId}</h2>
          <form onSubmit={uploadKaggle} className="space-y-3">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-gray-400 mb-1">Branch</label>
                <input value={kaggleBranch} onChange={(e) => setKaggleBranch(e.target.value)}
                  className="w-full bg-gray-800 border border-gray-700 rounded px-2 py-1 text-sm" />
              </div>
              <div>
                <label className="block text-xs text-gray-400 mb-1">PR Number (optional)</label>
                <input value={kagglePR} onChange={(e) => setKagglePR(e.target.value)}
                  type="number" className="w-full bg-gray-800 border border-gray-700 rounded px-2 py-1 text-sm" />
              </div>
            </div>
            <div>
              <label className="block text-xs text-gray-400 mb-1">Metrics JSON</label>
              <textarea value={kaggleMetrics} onChange={(e) => setKaggleMetrics(e.target.value)}
                rows={3} className="w-full bg-gray-800 border border-gray-700 rounded px-2 py-1 text-sm font-mono" />
            </div>
            <div className="flex gap-2">
              <button type="submit" className="btn-primary text-xs">Upload</button>
              <button type="button" onClick={() => setKaggleEvalId('')} className="btn-ghost text-xs">Cancel</button>
            </div>
          </form>
        </div>
      )}

      {/* Eval run history */}
      <div className="card">
        <h2 className="font-semibold text-indigo-300 mb-3">Run History</h2>
        {runs.length === 0 ? (
          <p className="text-gray-500 text-sm">No eval runs yet.</p>
        ) : (
          <table className="w-full text-xs">
            <thead>
              <tr className="text-gray-500 border-b border-gray-800">
                <th className="text-left py-1 pr-3">Eval</th>
                <th className="text-left py-1 pr-3">Branch</th>
                <th className="text-left py-1 pr-3">Status</th>
                <th className="text-left py-1 pr-3">Metrics</th>
                <th className="text-left py-1 pr-3">Δ</th>
                <th className="text-left py-1">Date</th>
              </tr>
            </thead>
            <tbody>
              {runs.map((r) => (
                <tr key={r.id} className="border-b border-gray-800 last:border-0">
                  <td className="py-1.5 pr-3 text-gray-300">{r.eval_name}</td>
                  <td className="py-1.5 pr-3 font-mono text-gray-500">{r.branch}</td>
                  <td className="py-1.5 pr-3">
                    <span className={r.status === 'success' ? 'badge-green' : r.status === 'running' ? 'badge-yellow' : 'badge-red'}>
                      {r.status}
                    </span>
                  </td>
                  <td className="py-1.5 pr-3 font-mono text-purple-300">
                    {r.metrics ? Object.entries(r.metrics).map(([k, v]) => `${k}: ${v}`).join(', ') : '—'}
                  </td>
                  <td className="py-1.5 pr-3 font-mono">
                    {r.metric_deltas
                      ? Object.entries(r.metric_deltas).map(([k, v]) => (
                          <span key={k} className={v >= 0 ? 'text-green-400' : 'text-red-400'}>
                            {k}: {v >= 0 ? '+' : ''}{v}
                          </span>
                        ))
                      : '—'}
                  </td>
                  <td className="py-1.5 text-gray-500">{r.created_at?.slice(0, 10)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
