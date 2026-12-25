import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'

export default function SavedPuzzles() {
  const [puzzles, setPuzzles] = useState([])
  useEffect(() => {
    api.get('/puzzles').then((r) => setPuzzles(r.data)).catch(() => {})
  }, [])
  const del = async (id) => {
    await api.delete(`/puzzles/${id}`)
    setPuzzles(puzzles.filter((p) => p.id !== id))
  }
  return (
    <div className="p-6 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold mb-4 title-3d">Saved Puzzles</h1>
      <ul className="space-y-3">
        {puzzles.map((p) => (
          <li key={p.id} className="glass p-4 flex justify-between items-center card-3d">
            <div>
              <p className="font-bold">{p.title}</p>
              <p className="text-sm text-slate-400">{p.difficulty} · {p.grid_rows}x{p.grid_columns}</p>
            </div>
            <div className="flex gap-2">
              <Link to={`/play/${p.id}`} className="btn-3d bg-blue-600 text-white px-3 py-1 rounded-lg text-sm">Play</Link>
              <button onClick={() => del(p.id)} className="btn-3d bg-red-500 text-white px-3 py-1 rounded-lg text-sm">Delete</button>
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}