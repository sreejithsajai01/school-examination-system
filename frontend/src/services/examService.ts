import api from './api'
import type { Examination, ExaminationSubject, Subject, ClassSubject, PaginatedResponse } from '../types'

export const examService = {
  list: (p?: Record<string, string>) =>
    api.get<PaginatedResponse<Examination>>('/examinations/', { params: p }).then(r => r.data),
  get: (id: string) => api.get<Examination>(`/examinations/${id}/`).then(r => r.data),
  create: (d: Partial<Examination>) => api.post<Examination>('/examinations/', d).then(r => r.data),
  update: (id: string, d: Partial<Examination>) =>
    api.patch<Examination>(`/examinations/${id}/`, d).then(r => r.data),
  subjects: (id: string) =>
    api.get<ExaminationSubject[]>(`/examinations/${id}/subjects/`).then(r => r.data),
  addSubject: (id: string, d: Partial<ExaminationSubject>) =>
    api.post<ExaminationSubject>(`/examinations/${id}/subjects/`, d).then(r => r.data),
  removeSubject: (examSubjectId: string) =>
    api.delete(`/examination-subjects/${examSubjectId}/`),
}

export const subjectService = {
  list: (p?: Record<string, string>) =>
    api.get<PaginatedResponse<Subject>>('/subjects/', { params: p }).then(r => r.data),
  create: (d: Partial<Subject>) => api.post<Subject>('/subjects/', d).then(r => r.data),
  update: (id: string, d: Partial<Subject>) =>
    api.patch<Subject>(`/subjects/${id}/`, d).then(r => r.data),
  classSubjects: (p?: Record<string, string>) =>
    api.get<PaginatedResponse<ClassSubject>>('/class-subjects/', { params: p }).then(r => r.data),
  assignToClass: (d: Partial<ClassSubject>) =>
    api.post<ClassSubject>('/class-subjects/', d).then(r => r.data),
}
