import { useEffect, useState } from 'react'
import { api } from '../api'

const MILESTONE_LABELS = {
  literature_review: 'Literature Review & Setup',
  feature_matching_impl: 'Feature Matching Algorithms',
  pythia_experiments: 'Pythia SAE Experiments',
  hyperparameter_ablation: 'Hyperparameter Ablation',
  gemma_scope_experiments: 'Gemma Scope Scale Study',
  writeup: 'Write-up & Submission',
}

const STATUS_CLASS = {
  on_track: 'badge-green',
  complete: 'badge-green',
  drifting: 'badge-yellow',
  blocked: 'badge-red',
  not_started: 'badge-gray',
}

export default function ProgressReport({ onNavigate }) {
  const [report, setReport] = useState(null)
  const [loading, setLoading] = useState(true)
  const [running, setRunning] = useState(false)
  const [deciding, setDeciding] = useState({})
  const [toast, setToast] = useState(null)

  useEffect(() => {
    api.getLatestReport().then((r) => { setReport(r); setLoading(false) }).catch(() => setLoading(false))
  }, [])

  const runJudge = async () => {
    setRunning(true)
    await api.runProgressJudge().catch(() => {})
    setRunning(false)
    setToast('Progress judge started — refresh in ~30s')
    setTimeout(() => setToast(null), 5000)
  }

  const decide = async (suggestionId, decision) => {
    setDeciding((d) => ({ ...d, [suggestionId]: true }))
    try {
      const res = await api.decideSuggestion(suggestionId, decision)
      setReport((prev) => ({
        ...prev,
        suggestions: prev.suggestions.map((s) =>
          s.id === suggestionId ? { ...s, decision } : s
        ),
      }))
      if (decision === 'accepted' && res.pr_url) {
        setToast(`Accepted! PR created: ${res.pr_url}`)
      } else if (decision === 'accepted') {
        setToast('Accepted and appended to decisions.log')
      }
      setTimeout(() => setToast(null), 6000)
    } catch (e) {
      setToast(`Error: ${e.message}`)
      setTimeout(() => setToast(null), 5000)
    }
    setDeciding((d) => ({ ...d, [suggestionId]: false }))
  }

  if (loading) return <div className="text-gray-500 text-center mt-10">Loading…</div>

  return (
    <div>
      {toast && (
        <div className="fixed top-4 right-4 bg-indigo-700 text-white px-4 py-2 rounded-lg shadow-lg text-sm z-50">
          {toast}
        </div>
      )}

      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold">Progress Report</h1>
        <button onClick={runJudge} disabled={running} className="btn-primary">
          {running ? 'Running…' : '▶ Run Progress Judge'}
        </button>
      </div>

      {!report ? (
        <div className="card text-gray-500">No progress reports yet. Click "Run Progress Judge" to generate one.</div>
      ) : (
        <div className="space-y-4">
          {/* Header */}
          <div className="card flex items-center gap-4">
            <div>
              <span className="text-xs text-gray-500">Overall Status</span>
              <div className={`mt-1 text-lg font-bold capitalize ${
                report.overall_status === 'on_track' ? 'text-green-400' :
                report.overall_status === 'drifting' ? 'text-yellow-400' : 'text-red-400'
              }`}>
                {report.overall_status?.replace('_', ' ')}
              </div>
            </div>
            <div className="text-xs text-gray-500 ml-auto">
              Generated: {report.created_at?.slice(0, 16).replace('T', ' ')} UTC
            </div>
          </div>

          {/* Milestones */}
          <div className="card">
            <h2 className="font-semibold mb-3 text-indigo-300">Milestones</h2>
            <div className="space-y-2">
              {Object.entries(report.milestone_statuses ?? {}).map(([k, v]) => (
                <div key={k} className="flex items-center justify-between">
                  <span className="text-sm text-gray-300">
                    {MILESTONE_LABELS[k] ?? k.replace(/_/g, ' ')}
                  </span>
                  <span className={STATUS_CLASS[v] ?? 'badge-gray'}>{v?.replace(/_/g, ' ')}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Suggestions */}
          <div className="card">
            <h2 className="font-semibold mb-3 text-purple-300">Suggestions</h2>
            {!report.suggestions?.length ? (
              <p className="text-gray-500 text-sm">No suggestions in this report.</p>
            ) : (
              <div className="space-y-3">
                {report.suggestions.map((s) => (
                  <div key={s.id} className="bg-gray-800 rounded-lg p-3">
                    <div className="flex items-start justify-between gap-3">
                      <div className="flex-1">
                        <p className="text-sm font-medium text-gray-200">{s.text}</p>
                        <p className="text-xs text-gray-400 mt-1">{s.reasoning}</p>
                        {s.triggering_refs && (
                          <p className="text-xs text-indigo-400 mt-1">Ref: {s.triggering_refs}</p>
                        )}
                      </div>
                      <div className="flex flex-col gap-1 shrink-0">
                        {s.decision === 'pending' ? (
                          <>
                            <button
                              onClick={() => decide(s.id, 'accepted')}
                              disabled={deciding[s.id]}
                              className="btn-primary text-xs"
                            >
                              Accept
                            </button>
                            <button
                              onClick={() => decide(s.id, 'rejected')}
                              disabled={deciding[s.id]}
                              className="btn-danger text-xs"
                            >
                              Reject
                            </button>
                            {s.suggestion_id !== undefined && (
                              <button
                                onClick={() => onNavigate?.('code')}
                                className="btn-ghost text-xs"
                              >
                                Implement
                              </button>
                            )}
                          </>
                        ) : (
                          <span className={s.decision === 'accepted' ? 'badge-green' : 'badge-red'}>
                            {s.decision}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
