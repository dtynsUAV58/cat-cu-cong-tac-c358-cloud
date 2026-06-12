export default function ProtectedRoute({ user, children }) {
  return user ? children : null
}
