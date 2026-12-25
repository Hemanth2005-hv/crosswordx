export default function DifficultySelector({ value, onChange }) {
  return (
    <select value={value} onChange={(e) => onChange(e.target.value)} className="input-3d px-2 py-1">
      <option value="easy">Easy</option>
      <option value="medium">Medium</option>
      <option value="hard">Hard</option>
    </select>
  )
}