import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import type { AxiosError } from 'axios'
import { Save, PenLine } from 'lucide-react'
import { examService } from '../../services/examService'
import { marksService } from '../../services/marksService'
import { studentService } from '../../services/studentService'
import { PageLoader, EmptyState } from '../../components/common/Loader'
import type { ExaminationSubject, Mark } from '../../types'

interface MarkEntry {
  student: string
  examination_subject: string
  original_marks: string | null
  attendance_status: 'PRESENT' | 'ABSENT' | 'EXEMPTED'
  attempt_number: number
}

function apiErrorMessage(err: unknown, fallback: string): string {
  const error = err as AxiosError<{ detail?: string; message?: string }>
  return error?.response?.data?.detail || error?.response?.data?.message || fallback
}

export default function MarksEntry() {
  const qc = useQueryClient()
  const [examId, setExamId] = useState('')
  const [entries, setEntries] = useState<Record<string, MarkEntry>>({})
  const [cellErrors, setCellErrors] = useState<Record<string, string>>({})
  const [saveError, setSaveError] = useState('')
  const [saved, setSaved] = useState(false)

  const { data: exams } = useQuery({ queryKey: ['examinations'], queryFn: () => examService.list() })
  const { data: examSubjects } = useQuery({
    queryKey: ['exam-subjects', examId],
    queryFn: () => examService.subjects(examId),
    enabled: !!examId,
  })
  const { data: existingMarks } = useQuery({
    queryKey: ['marks', { examination_subject__examination: examId }],
    queryFn: () => marksService.list({
      examination_subject__examination: examId,
      page_size: '200',
    }),
    enabled: !!examId,
  })

  // Get students actively enrolled in the exam's class (and year)
  const selectedExam = exams?.results?.find(e => e.id === examId)
  const { data: students } = useQuery({
    queryKey: ['students', {
      status: 'ACTIVE',
      academic_class: selectedExam?.academic_class,
      academic_year: selectedExam?.academic_year,
    }],
    queryFn: () => studentService.list({
      status: 'ACTIVE',
      academic_class: selectedExam!.academic_class,
      academic_year: selectedExam!.academic_year,
    }),
    enabled: !!selectedExam?.academic_class,
  })

  const saveMut = useMutation({
    mutationFn: (marks: MarkEntry[]) => marksService.bulkEntry(marks as unknown as Partial<Mark>[]),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['marks'] })
      setSaveError('')
      setCellErrors({})
      setSaved(true)
      setTimeout(() => setSaved(false), 3000)
    },
    onError: () => setSaved(false),
  })

  const key = (studentId: string, examSubjectId: string) => `${studentId}::${examSubjectId}`

  const setEntry = (studentId: string, examSubjectId: string, field: keyof MarkEntry, value: string) => {
    const k = key(studentId, examSubjectId)
    setEntries(prev => ({
      ...prev,
      [k]: {
        ...(prev[k] ?? { student: studentId, examination_subject: examSubjectId, original_marks: '', attendance_status: 'PRESENT', attempt_number: 1 }),
        [field]: value,
      },
    }))
  }

  const clearCellError = (k: string) => {
    setCellErrors(prev => {
      if (!(k in prev)) return prev
      const next = { ...prev }
      delete next[k]
      return next
    })
  }

  const handleMarkChange = (studentId: string, es: ExaminationSubject, raw: string) => {
    const k = key(studentId, es.id)
    if (raw === '') {
      clearCellError(k)
      setEntry(studentId, es.id, 'original_marks', '')
      return
    }
    const value = Number(raw)
    const max = Number(es.maximum_marks)
    if (!Number.isFinite(value)) return
    if (value < 0) {
      clearCellError(k)
      setEntry(studentId, es.id, 'original_marks', '0')
      return
    }
    if (value > max) {
      setCellErrors(prev => ({
        ...prev,
        [k]: `Maximum marks for ${es.subject_name ?? 'this subject'} is ${es.maximum_marks}.`,
      }))
      setEntry(studentId, es.id, 'original_marks', String(max))
      return
    }
    clearCellError(k)
    setEntry(studentId, es.id, 'original_marks', raw)
  }

  const handleSave = () => {
    setSaveError('')
    const maxBySubject = new Map(
      (examSubjects ?? []).map(es => [es.id, { max: Number(es.maximum_marks), name: es.subject_name ?? 'Subject' }]),
    )
    // Normalize: empty mark or non-PRESENT attendance must send null, not ""
    const payload = Object.values(entries)
      .filter(e => e.student && e.examination_subject)
      .map(e => ({
        ...e,
        original_marks:
          e.attendance_status === 'PRESENT' && e.original_marks !== ''
            ? e.original_marks
            : null,
      }))

    const invalid = payload.find(e => {
      if (e.original_marks === null) return false
      const info = maxBySubject.get(e.examination_subject)
      if (!info) return false
      const n = Number(e.original_marks)
      return !Number.isFinite(n) || n < 0 || n > info.max
    })
    if (invalid) {
      const info = maxBySubject.get(invalid.examination_subject)
      setSaveError(
        info
          ? `${info.name}: marks must be between 0 and ${info.max}.`
          : 'Marks must be valid numbers within the subject maximum.',
      )
      return
    }
    saveMut.mutate(payload)
  }

  return (
    <div className="space-y-5">
      <div className="card p-4 sm:p-5">
        <h3 className="font-semibold text-gray-900 mb-3 sm:mb-4">Select Examination</h3>
        <select
          value={examId}
          onChange={e => {
            setExamId(e.target.value)
            setEntries({})
            setCellErrors({})
            setSaveError('')
            setSaved(false)
            saveMut.reset()
          }}
          className="input-field max-w-sm"
        >
          <option value="">Choose examination…</option>
          {exams?.results?.map(e => (
            <option key={e.id} value={e.id}>{e.name}</option>
          ))}
        </select>
      </div>

      {examId && !examSubjects?.length && <PageLoader />}

      {examId && examSubjects && students && (
        <div className="card overflow-hidden">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between px-4 sm:px-5 py-4 border-b border-gray-100">
            <h3 className="font-semibold text-gray-900 flex items-center gap-2">
              <PenLine className="w-4 h-4 text-blue-600 flex-shrink-0" /> Marks Entry
            </h3>
            <div className="flex flex-wrap items-center gap-3">
              {saved && <span className="text-sm text-green-600 font-medium">✓ Saved</span>}
              {saveMut.isError && (
                <span className="text-sm text-red-600">
                  {apiErrorMessage(saveMut.error, 'Save failed')}
                </span>
              )}
              <button
                onClick={handleSave}
                disabled={saveMut.isPending || !Object.keys(entries).length}
                className="btn-primary flex items-center gap-2"
              >
                <Save className="w-4 h-4" />
                {saveMut.isPending ? 'Saving…' : 'Save Marks'}
              </button>
            </div>
          </div>
          {saveError && (
            <div className="px-4 sm:px-5 py-3 bg-red-50 border-b border-red-200 text-sm text-red-700">
              {saveError}
            </div>
          )}
          <div className="overflow-x-auto">
            <table className="w-full min-w-[800px]">
              <thead>
                <tr>
                  <th className="table-header">Admission No.</th>
                  <th className="table-header">Student Name</th>
                  {examSubjects.map(es => (
                    <th key={es.id} className="table-header">
                      {es.subject_name ?? es.subject}<br />
                      <span className="font-normal text-gray-400">/{es.maximum_marks}</span>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {!students.results?.length ? (
                  <tr><td colSpan={2 + examSubjects.length} className="text-center py-8 text-sm text-gray-400">No students found</td></tr>
                ) : students.results.map(student => (
                  <tr key={student.id} className="hover:bg-gray-50">
                    <td className="table-cell font-mono text-xs">{student.admission_number}</td>
                    <td className="table-cell font-medium">{student.full_name}</td>
                    {examSubjects.map(es => {
                      const k = key(student.id, es.id)
                      const existing = existingMarks?.results?.find(
                        m => m.student === student.id && m.examination_subject === es.id
                      )
                      const entry = entries[k]
                      const attendance = entry?.attendance_status ?? existing?.attendance_status ?? 'PRESENT'
                      const cellError = cellErrors[k]
                      return (
                        <td key={es.id} className="table-cell align-top">
                          <div className="flex flex-col gap-1">
                            <select
                              value={attendance}
                              onChange={e => {
                                const nextAttendance = e.target.value as MarkEntry['attendance_status']
                                setEntries(prev => {
                                  const current = prev[k]
                                  if (current) {
                                    return { ...prev, [k]: { ...current, attendance_status: nextAttendance } }
                                  }
                                  return {
                                    ...prev,
                                    [k]: {
                                      student: student.id,
                                      examination_subject: es.id,
                                      original_marks: existing?.original_marks ?? '',
                                      attendance_status: nextAttendance,
                                      attempt_number: existing?.attempt_number ?? 1,
                                    },
                                  }
                                })
                                if (nextAttendance !== 'PRESENT') clearCellError(k)
                              }}
                              className="text-xs border border-gray-200 rounded px-1.5 py-1 w-28"
                            >
                              <option value="PRESENT">Present</option>
                              <option value="ABSENT">Absent</option>
                              <option value="EXEMPTED">Exempted</option>
                            </select>
                            {attendance === 'PRESENT' && (
                              <input
                                type="number"
                                min={0}
                                max={Number(es.maximum_marks)}
                                step="0.01"
                                value={entry?.original_marks ?? existing?.original_marks ?? ''}
                                onChange={e => handleMarkChange(student.id, es, e.target.value)}
                                className={`text-sm border rounded px-2 py-1 w-20 ${
                                  cellError ? 'border-red-400 focus:ring-red-400' : 'border-gray-200'
                                }`}
                                placeholder="0"
                                aria-invalid={!!cellError}
                              />
                            )}
                            {cellError && (
                              <span className="text-[11px] leading-tight text-red-600 max-w-[9rem]">{cellError}</span>
                            )}
                            {attendance === 'ABSENT' && (
                              <span className="badge-red text-xs self-start">ABSENT</span>
                            )}
                          </div>
                        </td>
                      )
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {examId && !examSubjects?.length && (
        <EmptyState title="No subjects configured" description="Add subjects to this examination first." icon={PenLine} />
      )}
    </div>
  )
}
