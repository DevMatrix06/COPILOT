const BASE = '/api'

async function req(method, path, body) {
  const opts = {
    method,
    headers: { 'Content-Type': 'application/json' },
  }
  if (body !== undefined) opts.body = JSON.stringify(body)
  const res = await fetch(`${BASE}${path}`, opts)
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Request failed')
  }
  return res.json()
}

export const api = {
  // Papers
  getPapers: (params = {}) => {
    const qs = new URLSearchParams(params).toString()
    return req('GET', `/papers/${qs ? '?' + qs : ''}`)
  },
  getPaperStats: () => req('GET', '/papers/stats'),
  updatePaperStatus: (id, status) => req('PATCH', `/papers/${id}/status`, { status }),
  triggerPaperScout: () => req('POST', '/papers/scout'),

  // Progress
  getLatestReport: () => req('GET', '/progress/reports/latest'),
  getReports: () => req('GET', '/progress/reports'),
  runProgressJudge: () => req('POST', '/progress/run'),
  decideSuggestion: (id, decision) => req('PATCH', `/progress/suggestions/${id}`, { decision }),

  // Code agent
  getCodeRequests: () => req('GET', '/code/requests'),
  createCodeRequest: (body) => req('POST', '/code/requests', body),
  approveCodeRequest: (id, approved) => req('POST', `/code/requests/${id}/approve`, { approved }),
  getCodeRequest: (id) => req('GET', `/code/requests/${id}`),

  // Evals
  getEvalConfigs: () => req('GET', '/evals/configs'),
  getEvalRuns: () => req('GET', '/evals/runs'),
  getLatestMetrics: () => req('GET', '/evals/runs/latest-metrics'),
  triggerEval: (body) => req('POST', '/evals/run', body),
  getKaggleNotebook: (evalId) => req('GET', `/evals/kaggle-notebook/${evalId}`),
  uploadKaggleResults: (body) => req('POST', '/evals/kaggle-results', body),

  // Settings
  getSettings: () => req('GET', '/settings/'),
  updateKeywords: (body) => req('PUT', '/settings/keywords', body),
  getApiUsage: () => req('GET', '/settings/api-usage'),
  getGeminiLogs: () => req('GET', '/settings/gemini-logs'),
}
