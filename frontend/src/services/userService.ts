import api from './api'
import type { User } from '../types'

export interface UserCreatePayload {
  username: string
  email: string
  password: string
  first_name?: string
  last_name?: string
  role: User['role']
}

export const userService = {
  list: () => api.get<User[]>('/auth/users/').then(r => r.data),
  create: (d: UserCreatePayload) => api.post<User>('/auth/users/', d).then(r => r.data),
  update: (id: string, d: Partial<Pick<User, 'is_active' | 'first_name' | 'last_name' | 'email' | 'role'>>) =>
    api.patch<User>(`/auth/users/${id}/`, d).then(r => r.data),
}
