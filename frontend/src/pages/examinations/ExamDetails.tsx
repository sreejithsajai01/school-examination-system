import { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import type { AxiosError } from 'axios'
import { ArrowLeft, Plus, Trash2, AlertTriangle } from 'lucide-react'
import { examService, subjectService } from '../../services/examService'
import { PageLoader, ErrorMessage } from '../../components/common/Loader'
import Modal from '../../components/common/Modal'
import { useForm } from 'react-hook-form'
import type { ExaminationSubject } from '../../types'

function apiErrorMessage(err: unknown, fallback: string): string {
  const error = err as AxiosError<{ detail?: string; message?: string }>
  return error?.response?.data?.detail || error?.response?.data?.message || fallback
}

export default function ExamDetails() {
  const { id } = useParams<{ id: string }>()
  const qc = useQueryClient()
  const [showAdd, setShowAdd] = useState(false)
  const [deleteTarget, setDeleteTarget] = useState<ExaminationSubject | null>(null)

  const { data: exam, isLoading, error } = useQuery({
    queryKey: ['examination', id],
    queryFn: () => examService.get(id!),
    enabled: !!id,
  })
  const { data: examSubjects } = useQuery({
    queryKey: ['exam-subjects', id],
    queryFn: () => examService.subjects(id!),
    enabled: !!id,
  })
  const { data: subjects } = useQuery({
    queryKey: ['subjects'],
    queryFn: () => subjectService.list(),
  })

  const { register, handleSubmit, reset } = useForm<{
    subject: string; maximum_marks: string; passing_marks: string; examination_date: string
  }>()

  const addSubjectMut = useMutation({
    mutationFn: (d: { subject: string; maximum_marks: string; passing_marks: string; examination_date: string }) =>
      examService.addSubject(id!, d),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['exam-subjects', id] })
      qc.invalidateQueries({ queryKey: ['examination', id] })
      qc.invalidateQueries({ queryKey: ['examinations'] })
      setShowAdd(false)
      reset()
    },
  })

  const deleteSubjectMut = useMutation({
    mutationFn: (examSubjectId: string) => examService.removeSubject(examSubjectId),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['exam-subjects', id] })
      qc.invalidateQueries({ queryKey: ['examination', id] })
      qc.invalidateQueries({ queryKey: ['examinations'] })
      qc.invalidateQueries({ queryKey: ['marks'] })
      setDeleteTarget(null)
    },
  })

  if (isLoading) return <PageLoader />
  if (error || !exam) return <ErrorMessage message="Examination not found." />

  const STATUS_COLORS: Record<string, string> = {
    DRAFT: 'badge-gray', SCHEDULED: 'badge-blue', ONGOING: 'badge-yellow',
    COMPLETED: 'badge-green', PUBLISHED: 'badge-green',
  }

  const closeDeleteModal = () => {
    if (deleteSubjectMut.isPending) return
    setDeleteTarget(null)
    deleteSubjectMut.reset()
  }

  return (
    <div className="space-y-5 max-w-4xl">
      <Link to="/examinations" className="flex items-center gap-2 text-sm text-gray-500 hover:text-gray-900">
        <ArrowLeft className="w-4 h-4" /> Back to Examinations
      </Link>

      <div className="card p-4 sm:p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div className="min-w-0">
            <h2 className="text-xl font-bold text-gray-900 break-words">{exam.name}</h2>
            <p className="text-sm text-gray-500 mt-1">
              {exam.examination_type.replace(/_/g, ' ')} · {exam.start_date} to {exam.end_date}
            </p>
          </div>
          <span className={`${STATUS_COLORS[exam.status] ?? 'badge-gray'} self-start`}>{exam.status}</span>
        </div>
      </div>

      <div className="card">
        <div className="px-4 sm:px-5 py-4 border-b border-gray-100 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <h3 className="font-semibold text-gray-900">
            Examination Subjects ({examSubjects?.length ?? 0})
          </h3>
          <button
            onClick={() => { addSubjectMut.reset(); setShowAdd(true) }}
            className="btn-primary flex items-center justify-center gap-2 self-start sm:self-auto"
          >
            <Plus className="w-4 h-4" /> Add Subject
          </button>
        </div>
        {!examSubjects?.length ? (
          <div className="p-8 text-center text-sm text-gray-400">No subjects configured yet</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[640px]">
              <thead>
                <tr>
                  <th className="table-header">Subject</th>
                  <th className="table-header">Max Marks</th>
                  <th className="table-header">Pass Marks</th>
                  <th className="table-header">Exam Date</th>
                  <th className="table-header text-right">Actions</th>
                </tr>
              </thead>
              <tbody>
                {examSubjects.map(es => (
                  <tr key={es.id} className="hover:bg-gray-50">
                    <td className="table-cell font-medium">{es.subject_name ?? es.subject}</td>
                    <td className="table-cell">{es.maximum_marks}</td>
                    <td className="table-cell">{es.passing_marks}</td>
                    <td className="table-cell">{es.examination_date ?? '—'}</td>
                    <td className="table-cell">
                      <div className="flex justify-end">
                        <button
                          type="button"
                          onClick={() => { deleteSubjectMut.reset(); setDeleteTarget(es) }}
                          title="Remove subject from examination"
                          aria-label={`Remove ${es.subject_name ?? 'subject'}`}
                          className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs font-medium text-red-600 hover:bg-red-50 transition-colors"
                        >
                          <Trash2 className="w-4 h-4" /> Remove
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <Modal open={showAdd} onClose={() => setShowAdd(false)} title="Add Subject to Examination">
        <form onSubmit={handleSubmit(d => addSubjectMut.mutate(d))} className="space-y-4">
          {addSubjectMut.isError && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
              {apiErrorMessage(addSubjectMut.error, 'Failed to add subject. It may already be added.')}
            </div>
          )}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Subject</label>
            <select {...register('subject', { required: true })} className="input-field">
              <option value="">Select subject…</option>
              {subjects?.results?.map(s => (
                <option key={s.id} value={s.id}>{s.name}</option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Maximum Marks</label>
              <input
                type="number"
                step="0.01"
                min="0"
                {...register('maximum_marks', { required: true })}
                className="input-field"
                placeholder="100"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Passing Marks</label>
              <input
                type="number"
                step="0.01"
                min="0"
                {...register('passing_marks', { required: true })}
                className="input-field"
                placeholder="35"
              />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Examination Date (optional)</label>
            <input type="date" {...register('examination_date')} className="input-field" />
          </div>
          <div className="flex flex-col-reverse sm:flex-row sm:justify-end gap-3">
            <button type="button" onClick={() => setShowAdd(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={addSubjectMut.isPending} className="btn-primary">
              {addSubjectMut.isPending ? 'Adding…' : 'Add Subject'}
            </button>
          </div>
        </form>
      </Modal>

      <Modal
        open={!!deleteTarget}
        onClose={closeDeleteModal}
        title="Remove Subject from Examination"
        size="sm"
      >
        {deleteTarget && (
          <div className="space-y-4">
            <div className="flex items-start gap-3">
              <div className="w-9 h-9 rounded-full bg-red-50 flex items-center justify-center flex-shrink-0">
                <AlertTriangle className="w-5 h-5 text-red-600" />
              </div>
              <div className="text-sm text-gray-600">
                <p>
                  Remove <span className="font-semibold text-gray-900">{deleteTarget.subject_name ?? 'this subject'}</span>{' '}
                  from <span className="font-semibold text-gray-900">{exam.name}</span>?
                </p>
                <p className="mt-1 text-xs text-gray-500">
                  Subjects with marks already entered cannot be removed.
                </p>
              </div>
            </div>
            {deleteSubjectMut.isError && (
              <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
                {apiErrorMessage(deleteSubjectMut.error, 'Failed to remove subject.')}
              </div>
            )}
            <div className="flex flex-col-reverse sm:flex-row sm:justify-end gap-3">
              <button
                type="button"
                onClick={closeDeleteModal}
                disabled={deleteSubjectMut.isPending}
                className="btn-secondary"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={() => deleteSubjectMut.mutate(deleteTarget.id)}
                disabled={deleteSubjectMut.isPending}
                className="btn-danger flex items-center justify-center gap-2"
              >
                <Trash2 className="w-4 h-4" />
                {deleteSubjectMut.isPending ? 'Removing…' : 'Remove Subject'}
              </button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}
