import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  useEffect(() => {
    api.get('/dashboard/statistics').then((r) => setStats(r.data)).catch(() => {})
  }, [])
  return (
    <div className="p-6 max-w-5xl mx-auto">
      <h1 className="text-3xl font-bold mb-6 title-3d">Dashboard</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        {stats && Object.entries({
          'Puzzles Created': stats.total_puzzles_created,
          'Puzzles Solved': stats.total_puzzles_solved,
          'Saved': stats.saved_puzzles,
          'Success Rate': stats.success_rate + '%',
        }).map(([k, v]) => (
          <div key={k} className="glass card-3d p-4">
            <p className="text-slate-400 text-sm">{k}</p>
            <p className="text-2xl font-bold text-cyan-300">{v}</p>
          </div>
        ))}
      </div>
      <Link to="/create" className="btn-3d inline-block bg-gradient-to-r from-purple-600 to-cyan-500 text-white px-4 py-2 rounded-lg">Create New Puzzle</Link>
      {stats?.recent_puzzles?.length > 0 && (
        <div className="mt-6">
          <h2 className="text-xl font-bold mb-2 title-3d">Recent Puzzles</h2>
          <ul className="space-y-2">
            {stats.recent_puzzles.map((p) => (
              <li key={p.id} className="glass p-3 flex justify-between items-center">
                <span>{p.title}</span>
                <a href={`/play/${p.id}`} className="text-cyan-300">Play</a>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}