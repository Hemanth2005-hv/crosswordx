import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import { AuthProvider } from './context/AuthContext'
import Home from './pages/Home'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import CreatePuzzle from './pages/CreatePuzzle'
import PlayPuzzle from './pages/PlayPuzzle'
import SavedPuzzles from './pages/SavedPuzzles'
import Profile from './pages/Profile'

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <div className="scene min-h-screen" style={{ perspective: '1200px' }}>
          <Navbar />
          <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/create" element={<CreatePuzzle />} />
          <Route path="/play/:id" element={<PlayPuzzle />} />
          <Route path="/saved" element={<SavedPuzzles />} />
          <Route path="/profile" element={<Profile />} />
        </Routes>
        </div>
      </BrowserRouter>
    </AuthProvider>
  )
}