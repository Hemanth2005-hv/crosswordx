import { useState } from 'react'
import { Plus, Trash2 } from 'lucide-react'

export default function WordInputForm({ words, setWords }) {
  const add = () => setWords([...words, { answer: '', clue: '' }])
  const remove = (i) => setWords(words.filter((_, idx) => idx !== i))
  const update = (i, field, val) => {
    const next = [...words]
    next[i] = { ...next[i], [field]: val }
    setWords(next)
  }
  return (
    <div className="space-y-3">
      {words.map((w, i) => (
        <div key={i} className="flex gap-2 items-start">
          <input
            value={w.answer}
            onChange={(e) => update(i, 'answer', e.target.value)}
            placeholder="Answer"
            className="input-3d px-2 py-1 w-32 uppercase"
          />
          <input
            value={w.clue}
            onChange={(e) => update(i, 'clue', e.target.value)}
            placeholder="Clue"
            className="input-3d px-2 py-1 flex-1"
          />
          <button onClick={() => remove(i)} className="text-red-500 p-1">
            <Trash2 size={16} />
          </button>
        </div>
      ))}
      <button onClick={add} className="flex items-center gap-1 text-blue-600 text-sm">
        <Plus size={16} /> Add word
      </button>
    </div>
  )
}