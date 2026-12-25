import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Register() {
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [err, setErr] = useState('')
  const { register } = useAuth()
  const navigate = useNavigate()
  const submit = async (e) => {
    e.preventDefault()
    try {
      await register(username, email, password)
      navigate('/dashboard')
    } catch (e) {
      setErr(e.response?.data?.detail || 'Registration failed')
    }
  }
  return (
    <div className="min-h-screen flex items-center justify-center p-6">
      <form onSubmit={submit} className="glass p-8 w-96 space-y-4 card-3d">
        <h2 className="text-2xl font-bold title-3d">Register</h2>
        {err && <p className="text-red-400 text-sm">{err}</p>}
        <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="Username" className="input-3d w-full px-3 py-2" />
        <input value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email" className="input-3d w-full px-3 py-2" />
        <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Password" className="input-3d w-full px-3 py-2" />
        <button className="btn-3d w-full bg-gradient-to-r from-purple-600 to-cyan-500 text-white py-2 rounded-lg">Register</button>
        <p className="text-sm text-center text-slate-300">Have account? <Link to="/login" className="text-cyan-300">Login</Link></p>
      </form>
    </div>
  )
}