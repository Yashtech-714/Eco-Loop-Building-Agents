/**
 * API Gateway Client Service
 * Communicates ONLY with the API Gateway at http://localhost:8000
 */

import axios from 'axios'
import { AuthTokens, UnifiedDashboardData, UserProfile } from '../types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export const gatewayClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Attach Bearer token to request headers
gatewayClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 Unauthorized / Expired JWT Token automatically
gatewayClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      localStorage.removeItem('user_role')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export const apiService = {
  // Auth APIs
  async login(username: string, password: string): Promise<AuthTokens> {
    const res = await gatewayClient.post('/api/v1/auth/login', { username, password })
    return res.data.data
  },

  async getProfile(): Promise<UserProfile> {
    const res = await gatewayClient.get('/api/v1/auth/me')
    return res.data.data
  },

  // Aggregated Dashboard API
  async getUnifiedDashboard(): Promise<UnifiedDashboardData> {
    const res = await gatewayClient.get('/api/v1/dashboard')
    return res.data.data
  },

  // Simulation Control APIs (Proxied through Gateway)
  async startSimulation(mode: string = 'AI_OPTIMIZED'): Promise<any> {
    const res = await gatewayClient.post('/api/v1/sim/simulation/start', {
      idf_path: '/app/idf/building.idf',
      epw_path: '/app/idf/weather/climate.epw',
      mode,
      episode_duration_hours: 24,
    })
    return res.data.data
  },

  async stopSimulation(): Promise<any> {
    const res = await gatewayClient.post('/api/v1/sim/simulation/stop')
    return res.data.data
  },

  async pauseSimulation(): Promise<any> {
    const res = await gatewayClient.post('/api/v1/sim/simulation/pause')
    return res.data.data
  },

  async resumeSimulation(): Promise<any> {
    const res = await gatewayClient.post('/api/v1/sim/simulation/resume')
    return res.data.data
  },

  async restartSimulation(): Promise<any> {
    const res = await gatewayClient.post('/api/v1/sim/simulation/restart')
    return res.data.data
  },

  // Agent APIs
  async resetAgentMemory(): Promise<any> {
    const res = await gatewayClient.post('/api/v1/agent/agent/reset-memory')
    return res.data.data
  },

  async getAgentDecisions(): Promise<any> {
    const res = await gatewayClient.get('/api/v1/agent/agent/decisions')
    return res.data.data
  },
}
