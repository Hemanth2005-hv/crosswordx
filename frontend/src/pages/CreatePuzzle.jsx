import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../services/api'
import WordInputForm from '../components/WordInputForm'
import DifficultySelector from '../components/DifficultySelector'

export default function CreatePuzzle() {
  const [title, setTitle] = useState('My Crossword')
  const [difficulty, setDifficulty] = useState('medium')
  const [words, setWords] = useState([{ answer: '', clue: '' }, { answer: '', clue: '' }])
  const [result, setResult] = useState(null)
  const [saving, setSaving] = useState(false)
  const navigate = useNavigate()

  const generate = async () => {
    const payload = { title, difficulty, words: words.filter((w) => w.answer && w.clue) }
    const r = await api.post('/crossword/generate', payload)
    setResult(r.data)
  }

  const save = async () => {
    if (!result) return
    setSaving(true)
    try {
      const r = await api.post('/puzzles/save', {
        title, difficulty, grid: result.grid, words: result.words,
      })
      navigate(`/play/${r.data.id}`)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-6 title-3d">Create Crossword</h1>
      <div className="glass p-6 space-y-4 card-3d">
        <div className="flex gap-4 items-center">
          <input value={title} onChange={(e) => setTitle(e.target.value)} className="input-3d px-3 py-2 flex-1" placeholder="Title" />
          <DifficultySelector value={difficulty} onChange={setDifficulty} />
        </div>
        <WordInputForm words={words} setWords={setWords} />
        <div className="flex gap-3">
          <button onClick={generate} className="btn-3d bg-gradient-to-r from-purple-600 to-cyan-500 text-white px-4 py-2 rounded-lg">Generate</button>
          {result && (
            <button onClick={save} disabled={saving} className="btn-3d bg-green-600 text-white px-4 py-2 rounded-lg">
              {saving ? 'Saving...' : 'Save & Play'}
            </button>
          )}
        </div>
        {result && (
          <div className="mt-4">
            <p className="text-sm text-slate-300">
              Placed {result.statistics.placed_words}/{result.statistics.total_words}. Unplaced: {result.unplaced_words.join(', ') || 'none'}
            </p>
          </div>
        )}
      </div>
    </div>
  )
}