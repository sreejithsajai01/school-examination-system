import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, RefreshCw } from 'lucide-react'
import { supplementaryService } from '../../services/resultService'
import { examService } from '../../services/examService'
import { PageLoader, EmptyState } from '../../components/common/Loader'
import Modal from '../../components/common/Modal'
import { useForm } from 'react-hook-form'

export default function SupplementaryExams() {
  const qc = useQueryClient()
  const [showCreate, setShowCreate] = useState(false)
  const { data, isLoading } = useQuery({ queryKey: ['supplementary'], queryFn: () => supplementaryService.list() })
  const { data: exams } = useQuery({ queryKey: ['examinations'], queryFn: () => examService.list() })
  const { register, handleSubmit, reset } = useForm<{ original_examination: string; supplementary_examination: string }>()
  const createMut = useMutation({
    mutationFn: (d: { original_examination: string; supplementary_examination: string }) => supplementaryService.create(d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['supplementary'] }); setShowCreate(false); reset() },
  })

  if (isLoading) return <PageLoader />

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <h2 className="text-lg font-semibold text-gray-900">Supplementary Examinations</h2>
        <button onClick={() => setShowCreate(true)} className="btn-primary flex items-center justify-center gap-2 self-start sm:self-auto">
          <Plus className="w-4 h-4" /> Link Supplementary Exam
        </button>
      </div>
      <div className="card">
        {!(data as { results?: unknown[] })?.results?.length ? (
          <EmptyState title="No supplementary exams" description="Link a supplementary exam to an original." icon={RefreshCw} />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[700px]">
              <thead><tr>
                <th className="table-header">Original Examination</th>
                <th className="table-header">Supplementary Examination</th>
                <th className="table-header">Created</th>
              </tr></thead>
              <tbody>
                {((data as { results?: Array<{ id: string; original_examination: string; supplementary_examination: string; created_at: string }> })?.results ?? []).map(s => (
                  <tr key={s.id} className="hover:bg-gray-50">
                    <td className="table-cell">{s.original_examination}</td>
                    <td className="table-cell">{s.supplementary_examination}</td>
                    <td className="table-cell text-xs text-gray-500">
                      {new Date(s.created_at).toLocaleDateString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
      <Modal open={showCreate} onClose={() => setShowCreate(false)} title="Link Supplementary Exam">
        <form onSubmit={handleSubmit(d => createMut.mutate(d))} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Original Examination</label>
            <select {...register('original_examination', { required: true })} className="input-field">
              <option value="">Select…</option>
              {exams?.results?.map(e => <option key={e.id} value={e.id}>{e.name}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Supplementary Examination</label>
            <select {...register('supplementary_examination', { required: true })} className="input-field">
              <option value="">Select…</option>
              {exams?.results?.map(e => <option key={e.id} value={e.id}>{e.name}</option>)}
            </select>
          </div>
          <div className="flex flex-col-reverse sm:flex-row sm:justify-end gap-3">
            <button type="button" onClick={() => setShowCreate(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={createMut.isPending} className="btn-primary">Link</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
