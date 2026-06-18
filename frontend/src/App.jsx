import { useState } from 'react'
import Dashboard from './components/Dashboard'
import PaperFeed from './components/PaperFeed'
import ProgressReport from './components/ProgressReport'
import CodeAgent from './components/CodeAgent'
import EvalPanel from './components/EvalPanel'
import Settings from './components/Settings'

const NAV = [
  { id: 'dashboard', label: 'Dashboard' },
  { id: 'papers', label: 'Papers' },
  { id: 'progress', label: 'Progress' },
  { id: 'code', label: 'Code Agent' },
  { id: 'evals', label: 'Evals' },
  { id: 'settings', label: 'Settings' },
]

export default function App() {
  const [page, setPage] = useState('dashboard')

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100 flex flex-col">
      <nav className="border-b border-gray-800 bg-gray-900 px-6 py-3 flex items-center gap-6">
        <span className="text-indigo-400 font-bold text-lg tracking-tight mr-4">
          ⚗ Capstone Copilot
        </span>
        {NAV.map((n) => (
          <button
            key={n.id}
            onClick={() => setPage(n.id)}
            className={`text-sm font-medium transition-colors ${
              page === n.id
                ? 'text-indigo-400 border-b-2 border-indigo-400 pb-0.5'
                : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            {n.label}
          </button>
        ))}
      </nav>

      <main className="flex-1 p-6 max-w-7xl mx-auto w-full">
        {page === 'dashboard' && <Dashboard onNavigate={setPage} />}
        {page === 'papers' && <PaperFeed />}
        {page === 'progress' && <ProgressReport onNavigate={setPage} />}
        {page === 'code' && <CodeAgent />}
        {page === 'evals' && <EvalPanel />}
        {page === 'settings' && <Settings />}
      </main>
    </div>
  )
}
