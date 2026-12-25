import { useState } from 'react'
import type { AxiosError } from 'axios'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { BarChart2, Play, Send } from 'lucide-react'
import { examService } from '../../services/examService'
import { gradingService } from '../../services/gradingService'
import { resultService } from '../../services/resultService'
import { PageLoader, EmptyState } from '../../components/common/Loader'

function apiErrorMessage(err: unknown, fallback: string) {
  const error = err as AxiosError<{ detail?: string; message?: string }>
  const detail = error?.response?.data?.detail || error?.response?.data?.message
  if (detail) return detail
  if (error?.code === 'ECONNABORTED') {
    return 'Request timed out while the server was waking up. Please try again.'
  }
  if (!error?.response) {
    return 'Cannot reach the server. Check your connection and try again.'
  }
  return fallback
}

export default function ResultProcessing() {
  const qc = useQueryClient()
  const [examId, setExamId] = useState('')
  const [versionId, setVersionId] = useState('')
  const [preview, setPreview] = useState<unknown[]>([])
  const [published, setPublished] = useState(false)

  const { data: exams } = useQuery({ queryKey: ['examinations'], queryFn: () => examService.list() })
  const { data: schemes } = useQuery({ queryKey: ['grading-schemes'], queryFn: () => gradingService.listSchemes() })
  const { data: versions } = useQuery({
    queryKey: ['grading-versions', schemes?.results?.[0]?.id],
    queryFn: () => gradingService.listVersions(schemes!.results[0].id),
    enabled: !!schemes?.results?.length,
  })

  const calcMut = useMutation({
    mutationFn: () => resultService.calculate({ examination_id: examId, grading_version_id: versionId }),
    onSuccess: (data: { results: unknown[] }) => setPreview(data.results ?? []),
  })
  const publishMut = useMutation({
    mutationFn: () => resultService.publish({ examination_id: examId, grading_version_id: versionId }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['publications'] }); setPublished(true) },
  })

  return (
    <div className="space-y-5">
      <div className="card p-4 sm:p-5 space-y-4">
        <h3 className="font-semibold text-gray-900">Configure Result Calculation</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Examination</label>
            <select value={examId} onChange={e => setExamId(e.target.value)} className="input-field">
              <option value="">Select examination…</option>
              {exams?.results?.map(e => <option key={e.id} value={e.id}>{e.name}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Grading Version</label>
            <select value={versionId} onChange={e => setVersionId(e.target.value)} className="input-field">
              <option value="">Select version…</option>
              {versions?.map(v => (
                <option key={v.id} value={v.id}>Version {v.version_number} ({v.status})</option>
              ))}
            </select>
          </div>
        </div>
        <div className="flex flex-wrap gap-3">
          <button
            onClick={() => calcMut.mutate()}
            disabled={!examId || !versionId || calcMut.isPending}
            className="btn-secondary flex items-center justify-center gap-2"
          >
            <Play className="w-4 h-4" />
            {calcMut.isPending ? 'Calculating…' : 'Preview Results'}
          </button>
          {preview.length > 0 && (
            <button
              onClick={() => publishMut.mutate()}
              disabled={publishMut.isPending || published}
              className="btn-primary flex items-center justify-center gap-2"
            >
              <Send className="w-4 h-4" />
              {publishMut.isPending ? 'Publishing…' : published ? '✓ Published' : 'Publish Results'}
            </button>
          )}
        </div>
        {calcMut.isError && (
          <p className="text-sm text-red-600">
            {apiErrorMessage(calcMut.error, 'Calculation failed. Please try again.')}
          </p>
        )}
        {publishMut.isError && (
          <p className="text-sm text-red-600">
            {apiErrorMessage(
              publishMut.error,
              'Publish failed. An active publication may already exist — use Recalculate.',
            )}
          </p>
        )}
      </div>

      {preview.length > 0 && (
        <div className="card">
          <div className="px-4 sm:px-5 py-4 border-b border-gray-100">
            <h3 className="font-semibold text-gray-900">Preview — {preview.length} student results</h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[820px]">
              <thead><tr>
                <th className="table-header">Student</th>
                <th className="table-header">Admission No.</th>
                <th className="table-header">Obtained</th>
                <th className="table-header">Maximum</th>
                <th className="table-header">Percentage</th>
                <th className="table-header">Grade</th>
                <th className="table-header">Status</th>
              </tr></thead>
              <tbody>
                {(preview as Array<{ student_id: string; student_name?: string; admission_number?: string; total_obtained: string; total_maximum: string; percentage: string; overall_grade: string; result_status: string }>).map((r, i) => (
                  <tr key={r.student_id || i} className="hover:bg-gray-50">
                    <td className="table-cell font-medium text-gray-900">
                      {r.student_name || <span className="font-mono text-xs">{r.student_id.slice(0, 8)}…</span>}
                    </td>
                    <td className="table-cell font-mono text-xs">{r.admission_number || '—'}</td>
                    <td className="table-cell">{r.total_obtained}</td>
                    <td className="table-cell">{r.total_maximum}</td>
                    <td className="table-cell font-medium">{r.percentage}%</td>
                    <td className="table-cell"><span className="badge-blue font-bold">{r.overall_grade}</span></td>
                    <td className="table-cell">
                      <span className={r.result_status === 'PASS' ? 'badge-green' : 'badge-red'}>{r.result_status}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {!preview.length && !calcMut.isPending && (
        <EmptyState
          title="No preview yet"
          description="Select an examination and grading version, then click Preview Results."
          icon={BarChart2}
        />
      )}
    </div>
  )
}
