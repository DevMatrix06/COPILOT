import { useEffect, useState } from 'react'
import { api } from '../api'

const STATUS_CLASS = {
  pending: 'badge-gray',
  approved: 'badge-yellow',
  running: 'badge-yellow',
  success: 'badge-green',
  failed: 'badge-red',
}

export default function CodeAgent() {
  const [requests, setRequests] = useState([])
  const [description, setDescription] = useState('')
  const [files, setFiles] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [toast, setToast] = useState(null)
  const [expanded, setExpanded] = useState(null)

  const load = () => {
    api.getCodeRequests().then(setRequests).catch(() => {})
  }

  useEffect(() => {
    load()
    const iv = setInterval(load, 5000)
    return () => clearInterval(iv)
  }, [])

  const submit = async (e) => {
    e.preventDefault()
    if (!description.trim()) return
    setSubmitting(true)
    try {
      const fileList = files.split('\n').map((f) => f.trim()).filter(Boolean)
      const res = await api.createCodeRequest({
        description: description.trim(),
        target_files: fileList,
      })
      setRequests((prev) => [res, ...prev])
      setDescription('')
      setFiles('')
      setToast(`Request #${res.id} created. Review and approve below.`)
      setTimeout(() => setToast(null), 5000)
    } catch (e) {
      setToast(`Error: ${e.message}`)
      setTimeout(() => setToast(null), 5000)
    }
    setSubmitting(false)
  }

  const approve = async (id, approved) => {
    try {
      await api.approveCodeRequest(id, approved)
      load()
      setToast(approved ? `Request #${id} approved — Aider running in background` : `Request #${id} rejected`)
      setTimeout(() => setToast(null), 5000)
    } catch (e) {
      setToast(`Error: ${e.message}`)
      setTimeout(() => setToast(null), 5000)
    }
  }

  return (
    <div>
      {toast && (
        <div className="fixed top-4 right-4 bg-indigo-700 text-white px-4 py-2 rounded-lg shadow-lg text-sm z-50 max-w-sm">
          {toast}
        </div>
      )}

      <h1 className="text-2xl font-bold mb-4">Code Agent</h1>

      <div className="card mb-6">
        <h2 className="font-semibold text-purple-300 mb-3">New Change Request</h2>
        <form onSubmit={submit} className="space-y-3">
          <div>
            <label className="block text-xs text-gray-400 mb-1">Describe the change in plain English</label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              rows={3}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-gray-100 focus:outline-none focus:border-indigo-500"
              placeholder="e.g. Add a unit test for the optimal_assignment function in src/matching.py"
            />
          </div>
          <div>
            <label className="block text-xs text-gray-400 mb-1">
              Target files (one per line, optional — auto-detected if empty)
            </label>
            <textarea
              value={files}
              onChange={(e) => setFiles(e.target.value)}
              rows={2}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-gray-100 font-mono focus:outline-none focus:border-indigo-500"
              placeholder="src/matching.py&#10;tests/test_matching.py"
            />
          </div>
          <div className="flex items-center gap-2">
            <button type="submit" disabled={submitting || !description.trim()} className="btn-primary">
              {submitting ? 'Creating…' : 'Create Request'}
            </button>
            <span className="text-xs text-gray-500">You must approve before Aider runs.</span>
          </div>
        </form>
      </div>

      <div className="space-y-3">
        {requests.map((r) => (
          <RequestCard
            key={r.id}
            req={r}
            onApprove={approve}
            expanded={expanded === r.id}
            onToggle={() => setExpanded(expanded === r.id ? null : r.id)}
          />
        ))}
        {requests.length === 0 && (
          <div className="text-gray-500 text-center mt-10">No code change requests yet.</div>
        )}
      </div>
    </div>
  )
}

function RequestCard({ req: r, onApprove, expanded, onToggle }) {
  return (
    <div className="card">
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap mb-1">
            <span className="text-xs text-gray-500">#{r.id}</span>
            <span className={STATUS_CLASS[r.status] ?? 'badge-gray'}>{r.status}</span>
            <span className="text-xs text-gray-500">{r.created_at?.slice(0, 16).replace('T', ' ')}</span>
          </div>
          <p className="text-sm text-gray-200">{r.description}</p>
          {r.branch_name && (
            <p className="text-xs text-gray-500 mt-1 font-mono">Branch: {r.branch_name}</p>
          )}
          {r.pr_url && (
            <a href={r.pr_url} target="_blank" rel="noreferrer" className="text-xs text-indigo-400 hover:underline mt-1 block">
              PR #{r.pr_number} →
            </a>
          )}
        </div>
        <div className="flex flex-col gap-1 shrink-0">
          {r.status === 'pending' && (
            <>
              <button onClick={() => onApprove(r.id, true)} className="btn-primary text-xs">Approve</button>
              <button onClick={() => onApprove(r.id, false)} className="btn-danger text-xs">Reject</button>
            </>
          )}
          {r.aider_output && (
            <button onClick={onToggle} className="btn-ghost text-xs">
              {expanded ? 'Hide' : 'Logs'}
            </button>
          )}
        </div>
      </div>
      {expanded && r.aider_output && (
        <pre className="mt-3 bg-gray-950 rounded p-3 text-xs text-gray-400 overflow-auto max-h-64 whitespace-pre-wrap">
          {r.aider_output}
        </pre>
      )}
    </div>
  )
}
