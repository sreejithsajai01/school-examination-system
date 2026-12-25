import api from './api'
import type { GradingScheme, GradingVersion, GradeRange, PaginatedResponse } from '../types'

export const gradingService = {
  listSchemes: (p?: Record<string, string>) =>
    api.get<PaginatedResponse<GradingScheme>>('/grading-schemes/', { params: p }).then(r => r.data),
  createScheme: (d: Partial<GradingScheme>) =>
    api.post<GradingScheme>('/grading-schemes/', d).then(r => r.data),
  listVersions: (schemeId: string) =>
    api.get<GradingVersion[]>(`/grading-schemes/${schemeId}/versions/`).then(r => r.data),
  createVersion: (schemeId: string, d: Partial<GradingVersion>) =>
    api.post<GradingVersion>(`/grading-schemes/${schemeId}/versions/`, d).then(r => r.data),
  updateVersion: (id: string, d: Partial<GradingVersion>) =>
    api.patch<GradingVersion>(`/grading-versions/${id}/`, d).then(r => r.data),
  listRanges: (versionId: string) =>
    api.get<GradeRange[]>(`/grading-versions/${versionId}/ranges/`).then(r => r.data),
  createRange: (versionId: string, d: Partial<GradeRange>) =>
    api.post<GradeRange>(`/grading-versions/${versionId}/ranges/`, d).then(r => r.data),
  deleteRange: (id: string) =>
    api.delete(`/grade-ranges/${id}/`).then(r => r.data),
}
