import api from './api'
import type { Student, StudentEnrollment, SectionChangeLog, PaginatedResponse } from '../types'

export const studentService = {
  list: (p?: Record<string, string>) =>
    api.get<PaginatedResponse<Student>>('/students/', { params: p }).then(r => r.data),
  get: (id: string) => api.get<Student>(`/students/${id}/`).then(r => r.data),
  create: (d: Partial<Student>) => api.post<Student>('/students/', d).then(r => r.data),
  update: (id: string, d: Partial<Student>) =>
    api.patch<Student>(`/students/${id}/`, d).then(r => r.data),
  enrollments: (id: string) =>
    api.get<StudentEnrollment[]>(`/students/${id}/enrollments/`).then(r => r.data),
  enroll: (id: string, d: Partial<StudentEnrollment>) =>
    api.post<StudentEnrollment>(`/students/${id}/enrollments/`, d).then(r => r.data),
  transfer: (id: string, d: { new_class: string; new_section: string; academic_year: string; transfer_date: string }) =>
    api.post(`/students/${id}/transfer/`, d).then(r => r.data),
  sectionHistory: (id: string) =>
    api.get<SectionChangeLog[]>(`/students/${id}/section-history/`).then(r => r.data),
}
