import { useEffect, useState } from 'react'
import { useNavigate, useParams, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { ArrowLeft, RefreshCw } from 'lucide-react'
import { resultService } from '../../services/resultService'
import { gradingService } from '../../services/gradingService'
import { PageLoader, ErrorMessage } from '../../components/common/Loader'
import { apiErrorMessage } from '../../utils/apiError'

export default function ResultDetails() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const qc = useQueryClient()
  const [recalcVersionId, setRecalcVersionId] = useState('')

  const { data: pub, isLoading, error } = useQuery({
    queryKey: ['publication', id],
    queryFn: () => resultService.getPublication(id!),
    enabled: !!id,
  })
  const { data: studentResults } = useQuery({
    queryKey: ['student-results-pub', id],
    queryFn: () => resultService.studentResults(id!),
    enabled: !!id,
  })
  const { data: schemes } = useQuery({
    queryKey: ['grading-schemes'],
    queryFn: () => gradingService.listSchemes(),
  })
  const { data: versions } = useQuery({
    queryKey: ['grading-versions', schemes?.results?.[0]?.id],
    queryFn: () => gradingService.listVersions(schemes!.results[0].id),
    enabled: !!schemes?.results?.length,
  })

  useEffect(() => {
    if (!pub || !versions?.length) return
    const preferred = versions.find(v => v.id === pub.grading_version)
    if (preferred) setRecalcVersionId(preferred.id)
  }, [pub, versions, pub?.grading_version])

  const recalcMut = useMutation({
    mutationFn: () => resultService.recalculate(id!, { grading_version_id: recalcVersionId }),
    onSuccess: (newPublication: { id: string }) => {
      qc.invalidateQueries({ queryKey: ['publications'] })
      qc.invalidateQueries({ queryKey: ['publication', id] })
      qc.invalidateQueries({ queryKey: ['student-results-pub', id] })
      navigate(`/publications/${newPublication.id}`)
    },
  })

  if (isLoading) return <PageLoader />
  if (error || !pub) return <ErrorMessage message="Publication not found." />

  const STATUS = {
    PUBLISHED: 'badge-green', DRAFT: 'badge-gray',
    SUPERSEDED: 'badge-yellow', REQUIRES_RECALCULATION: 'badge-red',
  } as Record<string, string>

  return (
    <div className="space-y-5 max-w-5xl">
      <Link to="/publications" className="flex items-center gap-2 text-sm text-gray-500 hover:text-gray-900">
        <ArrowLeft className="w-4 h-4" /> Back to Publications
      </Link>

      <div className="card p-4 sm:p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div className="min-w-0">
            <h2 className="text-xl font-bold text-gray-900 break-words">{pub.examination_name}</h2>
            <p className="text-sm text-gray-500 mt-1">
              Version {pub.version_number} · Grading: {pub.grading_version_name}
            </p>
            {pub.published_at && (
              <p className="text-xs text-gray-400 mt-0.5">
                Published {new Date(pub.published_at).toLocaleString()} by {pub.published_by_username}
              </p>
            )}
          </div>
          <span className={`${STATUS[pub.publication_status] ?? 'badge-gray'} self-start`}>
            {pub.publication_status.replace(/_/g, ' ')}
          </span>
        </div>

        {pub.publication_status === 'REQUIRES_RECALCULATION' && (
          <div className="mt-4 flex flex-col sm:flex-row sm:items-end gap-3 p-4 bg-amber-50 border border-amber-200 rounded-lg">
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-amber-900">Recalculation Required</p>
              <p className="text-xs text-amber-700 mt-0.5">Marks were corrected. Select grading version and recalculate.</p>
            </div>
            <div className="flex flex-col sm:flex-row gap-2 w-full sm:w-auto">
              <select
                value={recalcVersionId}
                onChange={e => setRecalcVersionId(e.target.value)}
                className="input-field w-full sm:w-44"
              >
                <option value="">Select version…</option>
                {versions?.map(v => <option key={v.id} value={v.id}>v{v.version_number}</option>)}
              </select>
              <button
                onClick={() => recalcMut.mutate()}
                disabled={!recalcVersionId || recalcMut.isPending}
                className="btn-primary flex items-center justify-center gap-2 whitespace-nowrap"
              >
                <RefreshCw className="w-4 h-4" />
                {recalcMut.isPending ? 'Recalculating…' : 'Recalculate'}
              </button>
            </div>
          </div>
        )}
        {recalcMut.isError && (
          <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
            {apiErrorMessage(
              recalcMut.error,
              'Recalculation failed. Select an active grading version with valid grade ranges and try again.',
            )}
          </div>
        )}
      </div>

      <div className="card">
        <div className="px-4 sm:px-5 py-4 border-b border-gray-100">
          <h3 className="font-semibold text-gray-900">Student Results ({studentResults?.length ?? 0})</h3>
        </div>
        {!studentResults?.length ? (
          <div className="p-8 text-center text-sm text-gray-400">No student results</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[760px]">
              <thead>
                <tr>
                  <th className="table-header">Admission No.</th>
                  <th className="table-header">Student</th>
                  <th className="table-header">Obtained</th>
                  <th className="table-header">Maximum</th>
                  <th className="table-header">Percentage</th>
                  <th className="table-header">Grade</th>
                  <th className="table-header">Status</th>
                </tr>
              </thead>
              <tbody>
                {studentResults.map(r => (
                  <tr key={r.id} className="hover:bg-gray-50">
                    <td className="table-cell font-mono text-xs">{r.admission_number}</td>
                    <td className="table-cell font-medium">{r.student_name}</td>
                    <td className="table-cell">{r.total_marks}</td>
                    <td className="table-cell">{r.maximum_marks}</td>
                    <td className="table-cell font-semibold">{r.percentage}%</td>
                    <td className="table-cell">
                      <span className="badge-blue font-bold">{r.overall_grade}</span>
                    </td>
                    <td className="table-cell">
                      <span className={r.result_status === 'PASS' ? 'badge-green' : 'badge-red'}>
                        {r.result_status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
