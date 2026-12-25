import { useEffect, useRef, useMemo } from 'react'
import CrosswordCell from './CrosswordCell'

export default function CrosswordGrid({
  grid, words, userGrid, onCellChange, selected, setSelected, direction, setDirection,
}) {
  const inputRefs = useRef({})

  const rows = grid.length
  const cols = grid[0]?.length || 0

  const numberMap = useMemo(() => {
    const m = {}
    words.forEach((w) => {
      const key = `${w.start_row},${w.start_col}`
      if (!m[key]) m[key] = w.number
    })
    return m
  }, [words])

  const isBlack = (r, c) => grid[r][c] === '#'

  const activeWord = useMemo(() => {
    if (!selected) return null
    const { r, c } = selected
    // find word containing cell in direction
    const candidates = words.filter((w) => {
      if (w.direction !== direction) return false
      if (w.direction === 'across') {
        return w.start_row === r && c >= w.start_col && c < w.start_col + w.answer.length
      }
      return w.start_col === c && r >= w.start_row && r < w.start_row + w.answer.length
    })
    if (candidates.length) return candidates[0]
    // try other direction
    const other = direction === 'across' ? 'down' : 'across'
    const c2 = words.filter((w) => {
      if (w.direction !== other) return false
      if (w.direction === 'across') {
        return w.start_row === r && c >= w.start_col && c < w.start_col + w.answer.length
      }
      return w.start_col === c && r >= w.start_row && r < w.start_row + w.answer.length
    })
    return c2[0] || null
  }, [selected, direction, words])

  const highlightSet = useMemo(() => {
    const s = new Set()
    if (activeWord) {
      for (let i = 0; i < activeWord.answer.length; i++) {
        const r = activeWord.direction === 'across' ? activeWord.start_row : activeWord.start_row + i
        const c = activeWord.direction === 'across' ? activeWord.start_col + i : activeWord.start_col
        s.add(`${r},${c}`)
      }
    }
    return s
  }, [activeWord])

  useEffect(() => {
    if (selected) {
      const ref = inputRefs.current[`${selected.r},${selected.c}`]
      if (ref) ref.focus()
    }
  }, [selected])

  const moveNext = () => {
    if (!selected || !activeWord) return
    const { r, c } = selected
    let idx
    if (activeWord.direction === 'across') {
      idx = c - activeWord.start_col
    } else {
      idx = r - activeWord.start_row
    }
    const nextIdx = idx + 1
    if (nextIdx < activeWord.answer.length) {
      const nr = activeWord.direction === 'across' ? activeWord.start_row : activeWord.start_row + nextIdx
      const nc = activeWord.direction === 'across' ? activeWord.start_col + nextIdx : activeWord.start_col
      setSelected({ r: nr, c: nc })
    }
  }

  const movePrev = () => {
    if (!selected || !activeWord) return
    const { r, c } = selected
    let idx
    if (activeWord.direction === 'across') {
      idx = c - activeWord.start_col
    } else {
      idx = r - activeWord.start_row
    }
    const prevIdx = idx - 1
    if (prevIdx >= 0) {
      const nr = activeWord.direction === 'across' ? activeWord.start_row : activeWord.start_row + prevIdx
      const nc = activeWord.direction === 'across' ? activeWord.start_col + prevIdx : activeWord.start_col
      setSelected({ r: nr, c: nc })
    }
  }

  const moveArrow = (dr, dc) => {
    if (!selected) return
    let r = selected.r + dr
    let c = selected.c + dc
    while (r >= 0 && r < rows && c >= 0 && c < cols) {
      if (!isBlack(r, c)) {
        setSelected({ r, c })
        return
      }
      r += dr
      c += dc
    }
  }

  const handleKeyDown = (e, r, c) => {
    if (e.key === 'ArrowRight') { e.preventDefault(); moveArrow(0, 1) }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); moveArrow(0, -1) }
    else if (e.key === 'ArrowDown') { e.preventDefault(); moveArrow(1, 0) }
    else if (e.key === 'ArrowUp') { e.preventDefault(); moveArrow(-1, 0) }
    else if (e.key === 'Backspace') {
      e.preventDefault()
      if (userGrid[r][c]) {
        onCellChange(r, c, '')
      } else {
        movePrev()
      }
    } else if (e.key === ' ') {
      e.preventDefault()
      setDirection(direction === 'across' ? 'down' : 'across')
    }
  }

  const handleChange = (r, c, val) => {
    const v = val.toUpperCase().replace(/[^A-Z]/g, '')
    onCellChange(r, c, v)
    if (v) moveNext()
  }

  return (
    <div className="inline-block glass p-2" style={{ transformStyle: 'preserve-3d' }}>
      {grid.map((row, r) => (
        <div key={r} className="flex">
          {row.map((cell, c) => {
            const black = cell === '#'
            const num = numberMap[`${r},${c}`]
            const isSelected = selected && selected.r === r && selected.c === c
            const isHighlighted = highlightSet.has(`${r},${c}`)
            const userVal = userGrid?.[r]?.[c] || ''
            const isIncorrect = !black && userVal && userVal !== '' && userVal !== cell
            return (
              <CrosswordCell
                key={c}
                value={userVal}
                solution={cell}
                isBlack={black}
                number={num}
                isSelected={isSelected}
                isHighlighted={isHighlighted}
                isIncorrect={isIncorrect}
                onClick={() => {
                  setSelected({ r, c })
                  // toggle direction if cell in both
                }}
                onChange={(v) => handleChange(r, c, v)}
                onKeyDown={(e) => handleKeyDown(e, r, c)}
                inputRef={(el) => { inputRefs.current[`${r},${c}`] = el }}
              />
            )
          })}
        </div>
      ))}
    </div>
  )
}