export default function CluePanel({ words, onSelect, selectedNumber, direction }) {
  const across = words.filter((w) => w.direction === 'across').sort((a, b) => a.number - b.number)
  const down = words.filter((w) => w.direction === 'down').sort((a, b) => a.number - b.number)
  const render = (list, title) => (
    <div className="mb-4">
      <h3 className="font-bold mb-1 title-3d">{title}</h3>
      <ul className="space-y-1">
        {list.map((w) => (
          <li
            key={w.number + w.direction}
            onClick={() => onSelect(w)}
            className={`cursor-pointer text-sm p-2 rounded-lg transition ${
              selectedNumber === w.number && direction === w.direction
                ? 'bg-purple-500/30 border border-purple-400/40'
                : 'hover:bg-white/10'
            }`}
          >
            <span className="font-bold mr-1 text-cyan-300">{w.number}.</span>
            {w.clue}
          </li>
        ))}
      </ul>
    </div>
  )
  return (
    <div className="glass p-4 max-h-[60vh] overflow-auto">
      {render(across, 'Across')}
      {render(down, 'Down')}
    </div>
  )
}