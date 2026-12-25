import { useAuth } from '../context/AuthContext'

export default function Profile() {
  const { user } = useAuth()
  if (!user) return null
  return (
    <div className="p-6 max-w-md mx-auto">
      <h1 className="text-2xl font-bold mb-4 title-3d">Profile</h1>
      <div className="glass p-6 space-y-2 card-3d">
        <p><span className="font-bold text-cyan-300">Username:</span> {user.username}</p>
        <p><span className="font-bold text-cyan-300">Email:</span> {user.email}</p>
      </div>
    </div>
  )
}