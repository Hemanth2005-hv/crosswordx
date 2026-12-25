export default function CrosswordCell({
  value, solution, isBlack, number, isSelected, isHighlighted, isIncorrect, onChange, onClick, onKeyDown, inputRef,
}) {
  if (isBlack) {
    return <div className="w-9 h-9 cell-3d" style={{ background: 'linear-gradient(145deg,#0a0e23,#1a1f4a)', border: '1px solid rgba(255,255,255,0.08)' }} />
  }
  const bg = isSelected ? 'linear-gradient(145deg,#fbbf24,#f59e0b)' : isHighlighted ? 'linear-gradient(145deg,#93c5fd,#3b82f6)' : 'linear-gradient(145deg,#ffffff,#e2e8f0)'
  return (
    <div className="relative w-9 h-9 cell-3d" style={{ transformStyle: 'preserve-3d' }}>
      {number ? (
        <span className="absolute top-0 left-0.5 text-[9px] font-bold leading-none z-10" style={{ color: '#1e293b' }}>{number}</span>
      ) : null}
      <input
        ref={inputRef}
        value={value || ''}
        onClick={onClick}
        onKeyDown={onKeyDown}
        onChange={(e) => onChange(e.target.value.slice(-1))}
        maxLength={1}
        className="w-9 h-9 text-center font-bold uppercase border outline-none cell-input"
        style={{
          background: bg,
          color: isIncorrect ? '#dc2626' : '#0f172a',
          border: '1px solid rgba(15,23,42,0.2)',
          boxShadow: 'inset 0 1px 0 rgba(255,255,255,0.8), 0 2px 4px rgba(0,0,0,0.25)',
        }}
      />
    </div>
  )
}