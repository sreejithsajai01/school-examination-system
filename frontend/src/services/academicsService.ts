import api from './api'
import type { AcademicYear, Class, Section, PaginatedResponse } from '../types'

export const academicsService = {
  // Academic Years
  getYears: (p?: Record<string, string>) =>
    api.get<PaginatedResponse<AcademicYear>>('/academic-years/', { params: p }).then(r => r.data),
  createYear: (d: Partial<AcademicYear>) =>
    api.post<AcademicYear>('/academic-years/', d).then(r => r.data),
  updateYear: (id: string, d: Partial<AcademicYear>) =>
    api.patch<AcademicYear>(`/academic-years/${id}/`, d).then(r => r.data),

  // Classes
  getClasses: (p?: Record<string, string>) =>
    api.get<PaginatedResponse<Class>>('/classes/', { params: p }).then(r => r.data),
  createClass: (d: Partial<Class>) =>
    api.post<Class>('/classes/', d).then(r => r.data),

  // Sections
  getSections: (p?: Record<string, string>) =>
    api.get<PaginatedResponse<Section>>('/sections/', { params: p }).then(r => r.data),
  createSection: (d: Partial<Section>) =>
    api.post<Section>('/sections/', d).then(r => r.data),
}
