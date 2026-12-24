import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Save, PenLine } from 'lucide-react'
import { examService } from '../../services/examService'
import { marksService } from '../../services/marksService'
import { studentService } from '../../services/studentService'
import { academicsService } from '../../services/academicsService'
import { PageLoader, EmptyState, ErrorMessage } from '../../components/common/Loader'
import type { Mark } from '../../types'

interface MarkEntry {
  student: string
  examination_subject: string
  original_marks: string | null
  attendance_status: 'PRESENT' | 'ABSENT' | 'EXEMPTED'
  attempt_number: number
}

export default function MarksEntry() {
  const qc = useQueryClient()
  const [examId, setExamId] = useState('')
  const [entries, setEntries] = useState<Record<string, MarkEntry>>({})
  const [saved, setSaved] = useState(false)

  const { data: exams } = useQuery({ queryKey: ['examinations'], queryFn: () => examService.list() })
  const { data: examSubjects } = useQuery({
    queryKey: ['exam-subjects', examId],
    queryFn: () => examService.subjects(examId),
    enabled: !!examId,
  })
  const { data: existingMarks } = useQuery({
    queryKey: ['marks', { examination_subject__examination: examId }],
    queryFn: () => marksService.list({ examination_subject__examination: examId }),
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
      setSaved(true)
      setTimeout(() => setSaved(false), 3000)
    },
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

  const handleSave = () => {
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
    saveMut.mutate(payload)
  }

  return (
    <div className="space-y-5">
      <div className="card p-5">
        <h3 className="font-semibold text-gray-900 mb-4">Select Examination</h3>
        <select
          value={examId}
          onChange={e => { setExamId(e.target.value); setEntries({}) }}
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
        <div className="card overflow-x-auto">
          <div className="flex items-center justify-between px-5 py-4 border-b border-gray-100">
            <h3 className="font-semibold text-gray-900 flex items-center gap-2">
              <PenLine className="w-4 h-4 text-blue-600" /> Marks Entry
            </h3>
            <div className="flex items-center gap-3">
              {saved && <span className="text-sm text-green-600 font-medium">✓ Saved</span>}
              {saveMut.isError && <span className="text-sm text-red-600">Save failed</span>}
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
                    return (
                      <td key={es.id} className="table-cell">
                        <div className="flex flex-col gap-1">
                          <select
                            value={attendance}
                            onChange={e => setEntry(student.id, es.id, 'attendance_status', e.target.value)}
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
                              onChange={e => setEntry(student.id, es.id, 'original_marks', e.target.value)}
                              className="text-sm border border-gray-200 rounded px-2 py-1 w-20"
                              placeholder="0"
                            />
                          )}
                          {attendance === 'ABSENT' && (
                            <span className="badge-red text-xs">ABSENT</span>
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
      )}

      {examId && !examSubjects?.length && (
        <EmptyState title="No subjects configured" description="Add subjects to this examination first." icon={PenLine} />
      )}
    </div>
  )
}
