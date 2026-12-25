import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { LogOut } from 'lucide-react'
import Logo from './Logo'

export default function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  return (
    <nav className="glass-strong mx-4 mt-4 px-6 py-3 flex items-center justify-between sticky top-4 z-50">
      <Link to="/" className="font-bold text-lg title-3d flex items-center gap-2">
        <Logo size={28} /> CrosswordX
      </Link>
      <div className="flex gap-4 items-center">
        {user ? (
          <>
            <Link to="/dashboard" className="hover:text-cyan-300 transition">Dashboard</Link>
            <Link to="/create" className="hover:text-cyan-300 transition">Create</Link>
            <Link to="/saved" className="hover:text-cyan-300 transition">Saved</Link>
            <Link to="/profile" className="hover:text-cyan-300 transition">Profile</Link>
            <button onClick={() => { logout(); navigate('/') }} className="flex items-center gap-1 btn-3d bg-purple-600/80 px-3 py-1 rounded-lg">
              <LogOut size={16} /> Logout
            </button>
          </>
        ) : (
          <>
            <Link to="/login" className="hover:text-cyan-300 transition">Login</Link>
            <Link to="/register" className="hover:text-cyan-300 transition">Register</Link>
          </>
        )}
      </div>
    </nav>
  )
}