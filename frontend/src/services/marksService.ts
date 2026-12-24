import api from './api'
import type { Mark, MarkHistory, PaginatedResponse } from '../types'

export const marksService = {
  list: (p?: Record<string, string>) =>
    api.get<PaginatedResponse<Mark>>('/marks/', { params: p }).then(r => r.data),
  bulkEntry: (marks: Partial<Mark>[]) =>
    api.post<Mark[]>('/marks/bulk-entry/', { marks }).then(r => r.data),
  update: (id: string, d: Partial<Mark>) =>
    api.patch<Mark>(`/marks/${id}/`, d).then(r => r.data),
  applyGrace: (id: string, d: { grace_marks: string; reason: string }) =>
    api.post<Mark>(`/marks/${id}/grace/`, d).then(r => r.data),
  correct: (id: string, d: { new_marks: string; reason: string }) =>
    api.post<Mark>(`/marks/${id}/correct/`, d).then(r => r.data),
  history: (id: string) =>
    api.get<MarkHistory[]>(`/marks/${id}/history/`).then(r => r.data),
}
