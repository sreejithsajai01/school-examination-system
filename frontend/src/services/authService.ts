import api from './api'
import type { AuthTokens, LoginPayload, User } from '../types'

export const authService = {
  login: async (payload: LoginPayload): Promise<AuthTokens> => {
    const { data } = await api.post<AuthTokens>('/auth/login/', payload)
    localStorage.setItem('access_token', data.access)
    localStorage.setItem('refresh_token', data.refresh)
    return data
  },
  logout: async () => {
    const refresh = localStorage.getItem('refresh_token')
    try { await api.post('/auth/logout/', { refresh }) } catch {}
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  },
  me: async (): Promise<User> => {
    const { data } = await api.get<User>('/auth/me/')
    return data
  },
  updateMe: async (payload: Partial<Pick<User, 'first_name' | 'last_name' | 'email'>>): Promise<User> => {
    const { data } = await api.patch<User>('/auth/me/', payload)
    return data
  },
  isAuthenticated: () => !!localStorage.getItem('access_token'),
}
