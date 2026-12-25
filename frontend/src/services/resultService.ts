import api from './api'
import type { ResultPublication, StudentResult, AuditLog, PaginatedResponse } from '../types'

export const resultService = {
  calculate: (d: { examination_id: string; grading_version_id: string }) =>
    api.post('/results/publications/calculate/', d).then(r => r.data),
  publish: (d: { examination_id: string; grading_version_id: string }) =>
    api.post<ResultPublication>('/results/publications/publish/', d).then(r => r.data),
  listPublications: (p?: Record<string, string>) =>
    api.get<PaginatedResponse<ResultPublication>>('/results/publications/', { params: p }).then(r => r.data),
  getPublication: (id: string) =>
    api.get<ResultPublication>(`/results/publications/${id}/`).then(r => r.data),
  deletePublication: (id: string) =>
    api.delete(`/results/publications/${id}/`),
  recalculate: (id: string, d: { grading_version_id: string }) =>
    api.post<ResultPublication>(`/results/publications/${id}/recalculate/`, d).then(r => r.data),
  studentResults: (publicationId: string) =>
    api.get<StudentResult[]>(`/results/publications/${publicationId}/student-results/`).then(r => r.data),
  listStudentResults: (p?: Record<string, string>) =>
    api.get<PaginatedResponse<StudentResult>>('/results/student-results/', { params: p }).then(r => r.data),
  getStudentResult: (id: string) =>
    api.get<StudentResult>(`/results/student-results/${id}/`).then(r => r.data),
}

export const auditService = {
  list: (p?: Record<string, string>) =>
    api.get<PaginatedResponse<AuditLog>>('/audit-logs/', { params: p }).then(r => r.data),
}

export const supplementaryService = {
  list: (p?: Record<string, string>) =>
    api.get('/supplementary-exams/', { params: p }).then(r => r.data),
  create: (d: { original_examination: string; supplementary_examination: string }) =>
    api.post('/supplementary-exams/', d).then(r => r.data),
  attempts: (id: string) =>
    api.get(`/supplementary-exams/${id}/attempts/`).then(r => r.data),
  addAttempt: (id: string, d: Record<string, unknown>) =>
    api.post(`/supplementary-exams/${id}/attempts/`, d).then(r => r.data),
}
