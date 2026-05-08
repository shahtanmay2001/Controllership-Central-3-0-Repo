import React, { createContext, useContext, useState, useEffect, useCallback } from 'react'
import { api } from '@/lib/api'

interface AuthContextType {
  isAuthenticated: boolean
  userName: string
  userEmail: string
  login: (email: string, password: string) => Promise<void>
  logout: () => Promise<void>
}

const AuthContext = createContext<AuthContextType | null>(null)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [isAuthenticated, setIsAuthenticated] = useState(!!localStorage.getItem('access_token'))
  const [userName, setUserName] = useState(localStorage.getItem('user_name') || '')
  const [userEmail, setUserEmail] = useState(localStorage.getItem('user_email') || '')

  useEffect(() => {
    setIsAuthenticated(!!localStorage.getItem('access_token'))
    setUserName(localStorage.getItem('user_name') || '')
    setUserEmail(localStorage.getItem('user_email') || '')
  }, [])

  const login = useCallback(async (email: string, password: string) => {
    await api.login(email, password)
    setIsAuthenticated(true)
    setUserName(localStorage.getItem('user_name') || '')
    setUserEmail(localStorage.getItem('user_email') || '')
  }, [])

  const logout = useCallback(async () => {
    await api.logout()
    setIsAuthenticated(false)
    setUserName('')
    setUserEmail('')
  }, [])

  return (
    <AuthContext.Provider value={{ isAuthenticated, userName, userEmail, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
