export default function Logo({ size = 32, className = '' }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 64 64"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-label="CrosswordX logo"
    >
      <defs>
        <linearGradient id="lg1" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#7c5cff" />
          <stop offset="100%" stopColor="#22d3ee" />
        </linearGradient>
        <linearGradient id="lg2" x1="0" y1="0" x2="0" y2="64" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#ffffff" stopOpacity="0.9" />
          <stop offset="100%" stopColor="#c7d2fe" stopOpacity="0.7" />
        </linearGradient>
        <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="2" result="b" />
          <feMerge>
            <feMergeNode in="b" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
      {/* 3D base plate */}
      <rect x="6" y="10" width="52" height="52" rx="8" fill="url(#lg1)" opacity="0.25" />
      <rect x="4" y="8" width="52" height="52" rx="8" fill="url(#lg1)" opacity="0.4" />
      {/* grid */}
      <g filter="url(#glow)">
        <rect x="10" y="14" width="12" height="12" rx="2" fill="url(#lg2)" />
        <rect x="24" y="14" width="12" height="12" rx="2" fill="url(#lg2)" />
        <rect x="38" y="14" width="12" height="12" rx="2" fill="url(#lg2)" />
        <rect x="10" y="28" width="12" height="12" rx="2" fill="url(#lg2)" />
        <rect x="24" y="28" width="12" height="12" rx="2" fill="#0b1026" />
        <rect x="38" y="28" width="12" height="12" rx="2" fill="url(#lg2)" />
        <rect x="10" y="42" width="12" height="12" rx="2" fill="url(#lg2)" />
        <rect x="24" y="42" width="12" height="12" rx="2" fill="url(#lg2)" />
        <rect x="38" y="42" width="12" height="12" rx="2" fill="url(#lg2)" />
      </g>
      {/* highlighted letter */}
      <text x="16" y="24" fontSize="9" fontWeight="bold" fill="#7c5cff" fontFamily="system-ui">C</text>
      <text x="30" y="24" fontSize="9" fontWeight="bold" fill="#7c5cff" fontFamily="system-ui">W</text>
      {/* 3D corner accent */}
      <path d="M52 8 L60 0 L64 4 L56 12 Z" fill="url(#lg1)" opacity="0.9" />
    </svg>
  )
}