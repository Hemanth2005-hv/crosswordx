import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import api from '../services/api'
import CrosswordGrid from '../components/CrosswordGrid'
import CluePanel from '../components/CluePanel'

export default function PlayPuzzle() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [puzzle, setPuzzle] = useState(null)
  const [userGrid, setUserGrid] = useState(null)
  const [selected, setSelected] = useState({ r: 0, c: 0 })
  const [direction, setDirection] = useState('across')
  const [selectedWord, setSelectedWord] = useState(null)
  const [message, setMessage] = useState('')
  const [hintsLeft, setHintsLeft] = useState(5)

  useEffect(() => {
    api.get(`/puzzles/${id}`).then((r) => {
      setPuzzle(r.data)
      const g = r.data.grid
      setUserGrid(g.map((row) => row.map((cell) => (cell === '#' ? '#' : ''))))
      for (let r = 0; r < g.length; r++) {
        for (let c = 0; c < g[r].length; c++) {
          if (g[r][c] !== '#') { setSelected({ r, c }); return }
        }
      }
    }).catch(() => navigate('/'))
  }, [id])

  if (!puzzle || !userGrid) return <div className="p-6 text-slate-300">Loading...</div>

  const grid = puzzle.grid
  const words = puzzle.words

  const onCellChange = (r, c, v) => {
    const next = userGrid.map((row) => [...row])
    next[r][c] = v
    setUserGrid(next)
  }

  const submit = async () => {
    try {
      const r = await api.post(`/puzzles/${id}/submit`, { user_grid: userGrid, time_seconds: 0 })
      setMessage(r.data.all_correct ? 'All correct!' : `Correct letters: ${r.data.correct_letters}/${r.data.total_letters}`)
    } catch (e) {
      setMessage('Submit failed')
    }
  }

  const useHint = async (type) => {
    if (hintsLeft <= 0) { setMessage('No hints left'); return }
    try {
      const r = await api.post(`/puzzles/${id}/hint`, {
        hint_type: type,
        user_grid: userGrid,
        number: selectedWord?.number,
      })
      if (type === 'letter' && r.data.reveal) {
        const { row, col, letter } = r.data.reveal
        onCellChange(row, col, letter)
      }
      if (type === 'word' && r.data.grid) {
        setUserGrid(r.data.grid)
      }
      if (type === 'incorrect' && r.data.cell) {
        setMessage(`Incorrect cell at row ${r.data.cell.row + 1}, col ${r.data.cell.col + 1}`)
      }
      if (type === 'remaining') {
        setMessage(`Remaining word numbers: ${r.data.numbers.join(', ')}`)
      }
      setHintsLeft((h) => h - 1)
    } catch (e) {
      setMessage('Hint failed')
    }
  }

  const onSelectWord = (w) => {
    setSelectedWord(w)
    setSelected({ r: w.start_row, c: w.start_col })
    setDirection(w.direction)
  }

  const exportPdf = async () => {
    try {
      const r = await api.get(`/puzzles/${id}/pdf`, { responseType: 'blob' })
      const url = URL.createObjectURL(r.data)
      const a = document.createElement('a')
      a.href = url
      a.download = `puzzle_${id}.pdf`
      a.click()
      URL.revokeObjectURL(url)
    } catch (e) {
      window.print()
    }
  }

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold title-3d">{puzzle.title}</h1>
        <div className="flex gap-2">
          <button onClick={submit} className="btn-3d bg-green-600 text-white px-3 py-1 rounded-lg">Submit</button>
          <button onClick={exportPdf} className="btn-3d bg-slate-600 text-white px-3 py-1 rounded-lg">Print</button>
        </div>
      </div>
      {message && <p className="mb-3 text-cyan-300">{message}</p>}
      <div className="flex flex-col md:flex-row gap-6">
        <CrosswordGrid
          grid={grid}
          words={words}
          userGrid={userGrid}
          onCellChange={onCellChange}
          selected={selected}
          setSelected={setSelected}
          direction={direction}
          setDirection={setDirection}
        />
        <div className="flex-1 space-y-4">
          <CluePanel words={words} onSelect={onSelectWord} selectedNumber={selectedWord?.number} direction={direction} />
          <div className="glass p-4 space-y-2">
            <p className="font-bold text-cyan-300">Hints left: {hintsLeft}</p>
            <div className="flex flex-wrap gap-2">
              <button onClick={() => useHint('letter')} className="btn-3d bg-amber-500 text-white px-3 py-1 rounded-lg text-sm">Reveal Letter</button>
              <button onClick={() => useHint('word')} className="btn-3d bg-amber-500 text-white px-3 py-1 rounded-lg text-sm">Reveal Word</button>
              <button onClick={() => useHint('incorrect')} className="btn-3d bg-amber-500 text-white px-3 py-1 rounded-lg text-sm">Find Incorrect</button>
              <button onClick={() => useHint('remaining')} className="btn-3d bg-amber-500 text-white px-3 py-1 rounded-lg text-sm">Remaining</button>
            </div>
          </div>
          <button onClick={() => api.get(`/puzzles/${id}/solution`).then((r) => {
            const g = r.data.grid
            setUserGrid(g.map((row) => row.map((cell) => (cell === '#' ? '#' : cell))))
          })} className="text-sm text-slate-400 underline">Show Solution</button>
        </div>
      </div>
    </div>
  )
}