import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import type { AxiosError } from 'axios'
import {
  Scale, History, PencilLine, CheckCircle2, Search, AlertTriangle,
} from 'lucide-react'
import { examService } from '../../services/examService'
import { marksService } from '../../services/marksService'
import { PageLoader, EmptyState, ErrorMessage, Spinner } from '../../components/common/Loader'
import Pagination from '../../components/common/Pagination'
import Modal from '../../components/common/Modal'
import type { Mark } from '../../types'

const PAGE_SIZE = 20
type AdjustMode = 'GRACE' | 'CORRECTION'

function apiErrorMessage(err: unknown, fallback: string): string {
  const error = err as AxiosError<{ detail?: string; message?: string; errors?: Record<string, string[]> }>
  const data = error?.response?.data
  if (data?.detail) return data.detail
  if (data?.message) {
    const first = data.errors ? Object.values(data.errors).flat()[0] : undefined
    return first ? `${data.message}: ${first}` : data.message
  }
  return fallback
}

function effectiveMarks(mark: Mark): number {
  return (
    Number(mark.original_marks ?? 0) +
    mark.adjustments.reduce((sum, a) => sum + Number(a.adjustment_marks), 0)
  )
}

function fmt(value: number): string {
  return value.toFixed(2)
}

function signed(value: number): string {
  return `${value >= 0 ? '+' : ''}${fmt(value)}`
}

function AttendanceBadge({ status }: { status: Mark['attendance_status'] }) {
  const cls =
    status === 'PRESENT' ? 'badge-green' :
    status === 'ABSENT' ? 'badge-red' : 'badge-yellow'
  return <span className={cls}>{status}</span>
}

function AdjustmentModal({
  mark, mode, onClose, onDone,
}: {
  mark: Mark
  mode: AdjustMode
  onClose: () => void
  onDone: (message: string) => void
}) {
  const qc = useQueryClient()
  const original = Number(mark.original_marks ?? 0)
  const existing = mark.adjustments.reduce((sum, a) => sum + Number(a.adjustment_marks), 0)
  const current = original + existing
  const maximum = Number(mark.maximum_marks)

  const [value, setValue] = useState(mode === 'CORRECTION' ? fmt(current) : '')
  const [reason, setReason] = useState('')
  const [formError, setFormError] = useState('')

  const mut = useMutation({
    mutationFn: (payload: { value: string; reason: string }) =>
      mode === 'GRACE'
        ? marksService.applyGrace(mark.id, { grace_marks: payload.value, reason: payload.reason })
        : marksService.correct(mark.id, { new_marks: payload.value, reason: payload.reason }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['marks'] })
      qc.invalidateQueries({ queryKey: ['mark-history', mark.id] })
      qc.invalidateQueries({ queryKey: ['publications'] })
      onDone(
        mode === 'GRACE'
          ? `Grace marks applied to ${mark.student_name} — ${mark.subject_name}.`
          : `Mark correction saved for ${mark.student_name} — ${mark.subject_name}.`,
      )
    },
  })

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault()
    setFormError('')
    const trimmedReason = reason.trim()
    const numeric = Number(value)

    if (value.trim() === '' || !Number.isFinite(numeric)) {
      setFormError('Enter a valid number.')
      return
    }
    if (!trimmedReason) {
      setFormError('A reason is required for this adjustment.')
      return
    }
    if (mode === 'GRACE') {
      if (numeric <= 0) {
        setFormError('Grace marks must be greater than 0.')
        return
      }
      if (current + numeric > maximum + 1e-9) {
        setFormError(
          `Total (${fmt(current + numeric)}) would exceed maximum marks (${fmt(maximum)}). ` +
          `Available grace: ${fmt(Math.max(maximum - current, 0))}.`,
        )
        return
      }
    } else {
      if (numeric < 0 || numeric > maximum + 1e-9) {
        setFormError(`Marks must be between 0 and ${fmt(maximum)}.`)
        return
      }
    }
    mut.mutate({ value: value.trim(), reason: trimmedReason })
  }

  const isGrace = mode === 'GRACE'

  return (
    <Modal
      open
      onClose={() => { if (!mut.isPending) onClose() }}
      title={isGrace ? 'Apply Grace Marks' : 'Correct Mark'}
      size="md"
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="rounded-lg bg-gray-50 border border-gray-100 p-3 text-sm space-y-1">
          <div className="flex justify-between gap-4">
            <span className="text-gray-500">Student</span>
            <span className="font-medium text-gray-900 text-right">{mark.student_name}</span>
          </div>
          <div className="flex justify-between gap-4">
            <span className="text-gray-500">Subject</span>
            <span className="font-medium text-gray-900">{mark.subject_name}</span>
          </div>
          <div className="flex justify-between gap-4">
            <span className="text-gray-500">Original marks</span>
            <span className="font-medium text-gray-900">{fmt(original)} / {fmt(maximum)}</span>
          </div>
          <div className="flex justify-between gap-4">
            <span className="text-gray-500">Existing adjustments</span>
            <span className="font-medium text-gray-900">{signed(existing)}</span>
          </div>
          <div className="flex justify-between gap-4 border-t border-gray-200 pt-1 mt-1">
            <span className="text-gray-500">Current effective marks</span>
            <span className="font-semibold text-gray-900">{fmt(current)} / {fmt(maximum)}</span>
          </div>
        </div>

        {isGrace ? (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Grace Marks</label>
            <input
              type="number"
              min="0.01"
              max={Math.max(maximum - current, 0)}
              step="0.01"
              value={value}
              onChange={e => setValue(e.target.value)}
              className="input-field"
              placeholder="e.g. 5.00"
              autoFocus
            />
            <p className="mt-1 text-xs text-gray-500">
              Stored as a separate adjustment. The original mark ({fmt(original)}) is preserved.
            </p>
          </div>
        ) : (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">New Marks (effective total)</label>
            <input
              type="number"
              min="0"
              max={maximum}
              step="0.01"
              value={value}
              onChange={e => setValue(e.target.value)}
              className="input-field"
              placeholder={`0 – ${fmt(maximum)}`}
              autoFocus
            />
            <p className="mt-1 text-xs text-gray-500">
              The difference from the current effective mark ({fmt(current)}) is stored as a
              correction adjustment; the original mark ({fmt(original)}) is preserved.
            </p>
          </div>
        )}

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Reason</label>
          <textarea
            value={reason}
            onChange={e => setReason(e.target.value)}
            rows={3}
            className="input-field"
            placeholder={isGrace ? 'e.g. Moderation for question 12' : 'e.g. Script re-evaluation'}
          />
          <p className="mt-1 text-xs text-gray-500">Required. Recorded with the adjustment and approver.</p>
        </div>

        {formError && (
          <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
            <AlertTriangle className="w-4 h-4 mt-0.5 flex-shrink-0" />
            <span>{formError}</span>
          </div>
        )}
        {mut.isError && (
          <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
            <AlertTriangle className="w-4 h-4 mt-0.5 flex-shrink-0" />
            <span>{apiErrorMessage(mut.error, isGrace ? 'Failed to apply grace marks.' : 'Failed to correct mark.')}</span>
          </div>
        )}

        <div className="flex flex-col-reverse sm:flex-row sm:justify-end gap-3">
          <button
            type="button"
            onClick={onClose}
            disabled={mut.isPending}
            className="btn-secondary"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={mut.isPending}
            className="btn-primary flex items-center gap-2"
          >
            {isGrace ? <Scale className="w-4 h-4" /> : <PencilLine className="w-4 h-4" />}
            {mut.isPending
              ? (isGrace ? 'Applying…' : 'Saving…')
              : (isGrace ? 'Apply Grace' : 'Save Correction')}
          </button>
        </div>
      </form>
    </Modal>
  )
}

function HistoryModal({ mark, onClose }: { mark: Mark; onClose: () => void }) {
  const { data: history, isLoading, error } = useQuery({
    queryKey: ['mark-history', mark.id],
    queryFn: () => marksService.history(mark.id),
  })

  return (
    <Modal open onClose={onClose} title={`Mark History — ${mark.student_name}`} size="lg">
      <div className="space-y-5">
        <div className="rounded-lg bg-gray-50 border border-gray-100 p-3 text-sm grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-1">
          <div><span className="text-gray-500">Subject: </span><span className="font-medium">{mark.subject_name}</span></div>
          <div><span className="text-gray-500">Attendance: </span><AttendanceBadge status={mark.attendance_status} /></div>
          <div><span className="text-gray-500">Original marks: </span><span className="font-medium">{mark.original_marks ?? '—'}</span></div>
          <div><span className="text-gray-500">Maximum marks: </span><span className="font-medium">{mark.maximum_marks}</span></div>
        </div>

        <div>
          <h4 className="text-sm font-semibold text-gray-900 mb-2">Adjustments ({mark.adjustments.length})</h4>
          {!mark.adjustments.length ? (
            <p className="text-sm text-gray-400">No grace marks or corrections recorded.</p>
          ) : (
            <div className="space-y-2">
              {mark.adjustments.map(a => (
                <div key={a.id} className="border border-gray-100 rounded-lg p-3 text-sm">
                  <div className="flex items-center justify-between gap-3">
                    <span className={a.adjustment_type === 'GRACE' ? 'badge-green' : 'badge-yellow'}>
                      {a.adjustment_type}
                    </span>
                    <span className="font-semibold text-gray-900">{signed(Number(a.adjustment_marks))}</span>
                  </div>
                  <p className="mt-2 text-gray-700">{a.reason}</p>
                  <p className="mt-1 text-xs text-gray-400">
                    {new Date(a.created_at).toLocaleString()}
                    {a.approved_by_username ? ` · by ${a.approved_by_username}` : ''}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>

        <div>
          <h4 className="text-sm font-semibold text-gray-900 mb-2">Change History</h4>
          {isLoading ? (
            <div className="flex justify-center py-6"><Spinner /></div>
          ) : error ? (
            <ErrorMessage message="Failed to load mark history." />
          ) : !history?.length ? (
            <p className="text-sm text-gray-400">No mark changes recorded.</p>
          ) : (
            <div className="overflow-x-auto border border-gray-100 rounded-lg">
              <table className="w-full">
                <thead>
                  <tr>
                    <th className="table-header">Previous</th>
                    <th className="table-header">Updated</th>
                    <th className="table-header">Reason</th>
                    <th className="table-header">Changed By</th>
                    <th className="table-header">When</th>
                  </tr>
                </thead>
                <tbody>
                  {history.map(h => (
                    <tr key={h.id}>
                      <td className="table-cell">{h.previous_marks ?? '—'}</td>
                      <td className="table-cell font-medium">{h.updated_marks ?? '—'}</td>
                      <td className="table-cell">{h.reason}</td>
                      <td className="table-cell text-xs">{h.changed_by_username ?? '—'}</td>
                      <td className="table-cell text-xs text-gray-500">
                        {new Date(h.created_at).toLocaleString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </Modal>
  )
}

export default function GraceCorrections() {
  const [examId, setExamId] = useState('')
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [target, setTarget] = useState<{ mark: Mark; mode: AdjustMode } | null>(null)
  const [historyMark, setHistoryMark] = useState<Mark | null>(null)
  const [notice, setNotice] = useState('')

  const { data: exams } = useQuery({
    queryKey: ['examinations'],
    queryFn: () => examService.list(),
  })

  const { data: marksPage, isLoading: marksLoading, error: marksError } = useQuery({
    queryKey: ['marks', { examination: examId, page, search }],
    queryFn: () => marksService.list({
      examination_subject__examination: examId,
      page: String(page),
      page_size: String(PAGE_SIZE),
      ...(search.trim() ? { search: search.trim() } : {}),
    }),
    enabled: !!examId,
  })

  const marks = marksPage?.results ?? []

  return (
    <div className="space-y-5">
      <div className="card p-4 sm:p-5">
        <div className="flex flex-col md:flex-row md:items-end gap-3 sm:gap-4">
          <div className="w-full md:flex-1 min-w-0">
            <label className="block text-sm font-medium text-gray-700 mb-1">Select Examination</label>
            <select
              value={examId}
              onChange={e => {
                setExamId(e.target.value)
                setPage(1)
                setSearch('')
                setNotice('')
                setTarget(null)
                setHistoryMark(null)
              }}
              className="input-field w-full md:max-w-md"
            >
              <option value="">Choose examination…</option>
              {exams?.results?.map(e => (
                <option key={e.id} value={e.id}>{e.name}</option>
              ))}
            </select>
          </div>
          <p className="text-xs text-gray-500 max-w-md pb-2">
            Grace marks and corrections are stored as adjustments. Original marks are preserved,
            and every change requires a reason and records the approving user.
          </p>
        </div>
      </div>

      {notice && (
        <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-2 sm:gap-4 p-3 bg-green-50 border border-green-200 rounded-lg text-sm text-green-800">
          <span className="flex items-start gap-2">
            <CheckCircle2 className="w-4 h-4 mt-0.5 flex-shrink-0" />
            <span>
              {notice}{' '}
              <span className="text-green-700">
                If results are already published, recalculate them from{' '}
                <Link to="/publications" className="underline font-medium">Published Results</Link>.
              </span>
            </span>
          </span>
          <button onClick={() => setNotice('')} className="text-xs underline flex-shrink-0">Dismiss</button>
        </div>
      )}

      {!examId && (
        <EmptyState
          title="Select an examination"
          description="Choose an examination above to view marks and apply grace marks or corrections."
          icon={Scale}
        />
      )}

      {examId && marksLoading && <PageLoader />}

      {examId && !marksLoading && marksError && (
        <ErrorMessage message="Failed to load marks for this examination." />
      )}

      {examId && !marksLoading && !marksError && (
        <div className="card overflow-hidden">
          <div className="flex flex-col sm:flex-row sm:flex-wrap sm:items-center sm:justify-between gap-3 px-4 sm:px-5 py-4 border-b border-gray-100">
            <h3 className="font-semibold text-gray-900 flex items-center gap-2">
              <Scale className="w-4 h-4 text-blue-600" />
              Grace Marks &amp; Corrections ({marksPage?.count ?? 0})
            </h3>
            <div className="relative w-full sm:max-w-xs">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
              <input
                type="text"
                value={search}
                onChange={e => { setSearch(e.target.value); setPage(1) }}
                placeholder="Search student or admission no.…"
                className="input-field pl-9"
              />
            </div>
          </div>

          {!marks.length ? (
            <EmptyState
              title="No marks found"
              description="Enter marks for this examination first on the Marks Entry page."
              icon={Scale}
            />
          ) : (
            <>
              <div className="overflow-x-auto">
                <table className="w-full min-w-[960px]">
                <thead>
                  <tr>
                    <th className="table-header">Student</th>
                    <th className="table-header">Subject</th>
                    <th className="table-header">Attendance</th>
                    <th className="table-header">Max</th>
                    <th className="table-header">Original</th>
                    <th className="table-header">Adjustments</th>
                    <th className="table-header">Effective</th>
                    <th className="table-header">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {marks.map(mark => {
                    const present = mark.attendance_status === 'PRESENT'
                    const current = effectiveMarks(mark)
                    return (
                      <tr key={mark.id} className="hover:bg-gray-50">
                        <td className="table-cell font-medium">{mark.student_name}</td>
                        <td className="table-cell">{mark.subject_name}</td>
                        <td className="table-cell">
                          <AttendanceBadge status={mark.attendance_status} />
                        </td>
                        <td className="table-cell">{mark.maximum_marks}</td>
                        <td className="table-cell">
                          {mark.original_marks !== null ? mark.original_marks : '—'}
                        </td>
                        <td className="table-cell">
                          {!mark.adjustments.length ? (
                            <span className="text-gray-400">—</span>
                          ) : (
                            <div className="flex flex-wrap gap-1">
                              {mark.adjustments.map(a => (
                                <span
                                  key={a.id}
                                  className={a.adjustment_type === 'GRACE' ? 'badge-green' : 'badge-yellow'}
                                  title={a.reason}
                                >
                                  {a.adjustment_type === 'GRACE' ? 'Grace' : 'Corr.'} {signed(Number(a.adjustment_marks))}
                                </span>
                              ))}
                            </div>
                          )}
                        </td>
                        <td className="table-cell font-semibold">
                          {present ? fmt(current) : '—'}
                        </td>
                        <td className="table-cell">
                          <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
                            <button
                              type="button"
                              onClick={() => setTarget({ mark, mode: 'GRACE' })}
                              disabled={!present}
                              title={present ? 'Apply grace marks' : 'Grace marks apply only to PRESENT marks'}
                              className="inline-flex items-center gap-1 text-xs font-medium text-green-700 hover:text-green-900 disabled:opacity-40 disabled:cursor-not-allowed"
                            >
                              <Scale className="w-3.5 h-3.5" /> Grace
                            </button>
                            <button
                              type="button"
                              onClick={() => setTarget({ mark, mode: 'CORRECTION' })}
                              disabled={!present}
                              title={present ? 'Correct mark' : 'Corrections apply only to PRESENT marks'}
                              className="inline-flex items-center gap-1 text-xs font-medium text-amber-700 hover:text-amber-900 disabled:opacity-40 disabled:cursor-not-allowed"
                            >
                              <PencilLine className="w-3.5 h-3.5" /> Correct
                            </button>
                            <button
                              type="button"
                              onClick={() => setHistoryMark(mark)}
                              className="inline-flex items-center gap-1 text-xs font-medium text-gray-600 hover:text-gray-900"
                            >
                              <History className="w-3.5 h-3.5" /> History
                            </button>
                          </div>
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
              </div>
              <Pagination
                count={marksPage?.count ?? 0}
                page={page}
                pageSize={PAGE_SIZE}
                onPage={setPage}
              />
            </>
          )}
        </div>
      )}

      {target && (
        <AdjustmentModal
          key={`${target.mark.id}-${target.mode}`}
          mark={target.mark}
          mode={target.mode}
          onClose={() => setTarget(null)}
          onDone={message => {
            setNotice(message)
            setTarget(null)
          }}
        />
      )}

      {historyMark && (
        <HistoryModal
          key={historyMark.id}
          mark={historyMark}
          onClose={() => setHistoryMark(null)}
        />
      )}
    </div>
  )
}
