/**
 * Authentication Zustand Store
 */

import { create } from 'zustand'
import { apiService } from '../services/api'
import { UserRole } from '../types'

interface AuthState {
  isAuthenticated: boolean
  username: string
  role: UserRole
  token: string | null
  login: (u: string, p: string) => Promise<boolean>
  logout: () => void
  checkAuth: () => Promise<void>
}

export const useAuthStore = create<AuthState>((set) => ({
  isAuthenticated: !!localStorage.getItem('access_token'),
  username: localStorage.getItem('username') || 'operator',
  role: (localStorage.getItem('user_role') as UserRole) || 'Operator',
  token: localStorage.getItem('access_token'),

  login: async (username: string, password: string) => {
    try {
      const data = await apiService.login(username, password)
      localStorage.setItem('access_token', data.access_token)
      localStorage.setItem('user_role', data.user_role)
      localStorage.setItem('username', username)

      set({
        isAuthenticated: true,
        token: data.access_token,
        role: data.user_role,
        username,
      })
      return true
    } catch (e) {
      return false
    }
  },

  logout: () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('user_role')
    localStorage.removeItem('username')
    set({ isAuthenticated: false, token: null, username: '', role: 'Viewer' })
  },

  checkAuth: async () => {
    try {
      const profile = await apiService.getProfile()
      set({ username: profile.username, role: profile.role, isAuthenticated: true })
    } catch (e) {
      // Keep existing local state if profile fails
    }
  },
}))
