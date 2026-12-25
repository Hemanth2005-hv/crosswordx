import { Link } from 'react-router-dom'
import Logo from '../components/Logo'

export default function Home() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-6 text-center relative overflow-hidden">
      <div className="floating">
        <Logo size={96} className="mx-auto mb-4" />
      </div>
      <h1 className="text-6xl font-bold mb-4 title-3d">CrosswordX</h1>
      <p className="text-xl mb-8 max-w-2xl text-slate-300">Create and solve dynamic crossword puzzles from your own words and clues.</p>
      <div className="flex gap-4">
        <Link to="/register" className="btn-3d bg-gradient-to-r from-purple-600 to-cyan-500 text-white px-6 py-3 rounded-lg font-semibold">Get Started</Link>
        <Link to="/login" className="btn-3d glass px-6 py-3 rounded-lg font-semibold">Login</Link>
      </div>
      <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-6 max-w-4xl w-full">
        {['Generate', 'Solve', 'Export'].map((t) => (
          <div key={t} className="glass card-3d p-6 text-center">
            <h3 className="text-xl font-bold mb-2 title-3d">{t}</h3>
            <p className="text-slate-400 text-sm">Dynamic crossword experience in a 3D world.</p>
          </div>
        ))}
      </div>
    </div>
  )
}