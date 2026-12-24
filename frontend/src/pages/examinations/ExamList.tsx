import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import type { AxiosError } from 'axios'
import { Plus, Eye, ClipboardList } from 'lucide-react'
import { Link } from 'react-router-dom'
import { examService } from '../../services/examService'
import { academicsService } from '../../services/academicsService'
import { PageLoader, EmptyState } from '../../components/common/Loader'
import Modal from '../../components/common/Modal'
import Pagination from '../../components/common/Pagination'
import { useForm } from 'react-hook-form'

const STATUS_COLORS: Record<string, string> = {
  DRAFT: 'badge-gray', SCHEDULED: 'badge-blue', ONGOING: 'badge-yellow',
  COMPLETED: 'badge-green', PUBLISHED: 'badge-green',
}

function apiErrorMessage(err: unknown, fallback: string): string {
  const error = err as AxiosError<{ detail?: string; message?: string }>
  return error?.response?.data?.detail || error?.response?.data?.message || fallback
}

export default function ExamList() {
  const qc = useQueryClient()
  const [page, setPage] = useState(1)
  const [showCreate, setShowCreate] = useState(false)

  const { data, isLoading } = useQuery({
    queryKey: ['examinations', page],
    queryFn: () => examService.list({ page: String(page) }),
  })
  const { data: years } = useQuery({ queryKey: ['academic-years'], queryFn: () => academicsService.getYears() })
  const { data: classes } = useQuery({ queryKey: ['classes'], queryFn: () => academicsService.getClasses() })

  const { register, handleSubmit, reset } = useForm<{
    name: string; academic_year: string; academic_class: string
    examination_type: string; start_date: string; end_date: string
  }>()

  const createMut = useMutation({
    mutationFn: (d: Parameters<typeof examService.create>[0]) => examService.create(d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['examinations'] }); setShowCreate(false); reset() },
  })

  if (isLoading) return <PageLoader />

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <h2 className="text-lg font-semibold text-gray-900">Examinations ({data?.count ?? 0})</h2>
        <button onClick={() => setShowCreate(true)} className="btn-primary flex items-center justify-center gap-2 self-start sm:self-auto">
          <Plus className="w-4 h-4" /> Create Examination
        </button>
      </div>

      <div className="card">
        {!data?.results?.length ? (
          <EmptyState title="No examinations" description="Create your first examination." icon={ClipboardList} />
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[720px]">
                <thead><tr>
                  <th className="table-header">Name</th>
                  <th className="table-header">Type</th>
                  <th className="table-header">Start</th>
                  <th className="table-header">End</th>
                  <th className="table-header">Status</th>
                  <th className="table-header">Actions</th>
                </tr></thead>
                <tbody>
                  {data.results.map(e => (
                    <tr key={e.id} className="hover:bg-gray-50">
                      <td className="table-cell font-medium">{e.name}</td>
                      <td className="table-cell">{e.examination_type.replace(/_/g, ' ')}</td>
                      <td className="table-cell">{e.start_date}</td>
                      <td className="table-cell">{e.end_date}</td>
                      <td className="table-cell">
                        <span className={STATUS_COLORS[e.status] ?? 'badge-gray'}>{e.status}</span>
                      </td>
                      <td className="table-cell">
                        <Link to={`/examinations/${e.id}`} className="p-1.5 hover:bg-blue-50 rounded text-blue-600 inline-flex">
                          <Eye className="w-4 h-4" />
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <Pagination count={data.count} page={page} pageSize={20} onPage={setPage} />
          </>
        )}
      </div>

      <Modal open={showCreate} onClose={() => setShowCreate(false)} title="Create Examination" size="lg">
        <form onSubmit={handleSubmit(d => createMut.mutate(d as Parameters<typeof examService.create>[0]))} className="space-y-4">
          {createMut.isError && <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">{apiErrorMessage(createMut.error, 'Failed to create examination.')}</div>}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Examination Name</label>
            <input {...register('name', { required: true })} className="input-field" placeholder="e.g. First Term Examination 2024" />
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Academic Year</label>
              <select {...register('academic_year', { required: true })} className="input-field">
                <option value="">Select year</option>
                {years?.results?.map(y => <option key={y.id} value={y.id}>{y.name}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Class</label>
              <select {...register('academic_class', { required: true })} className="input-field">
                <option value="">Select class</option>
                {classes?.results?.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Type</label>
              <select {...register('examination_type', { required: true })} className="input-field">
                {['UNIT_TEST','FIRST_TERM','SECOND_TERM','ANNUAL','SUPPLEMENTARY','OTHER'].map(t => (
                  <option key={t} value={t}>{t.replace(/_/g,' ')}</option>
                ))}
              </select>
            </div>
            <div />
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Start Date</label>
              <input type="date" {...register('start_date', { required: true })} className="input-field" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">End Date</label>
              <input type="date" {...register('end_date', { required: true })} className="input-field" />
            </div>
          </div>
          <div className="flex flex-col-reverse sm:flex-row sm:justify-end gap-3 pt-2">
            <button type="button" onClick={() => setShowCreate(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={createMut.isPending} className="btn-primary">
              {createMut.isPending ? 'Creating…' : 'Create Examination'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
