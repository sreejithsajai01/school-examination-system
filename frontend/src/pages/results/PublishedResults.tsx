import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { FileCheck, Eye, Trash2 } from 'lucide-react'
import { Link } from 'react-router-dom'
import { resultService } from '../../services/resultService'
import { PageLoader, EmptyState } from '../../components/common/Loader'
import Pagination from '../../components/common/Pagination'
import Modal from '../../components/common/Modal'
import { apiErrorMessage } from '../../utils/apiError'
import type { ResultPublication } from '../../types'

const STATUS_COLORS: Record<string, string> = {
  PUBLISHED: 'badge-green', DRAFT: 'badge-gray',
  SUPERSEDED: 'badge-yellow', REQUIRES_RECALCULATION: 'badge-red',
}

export default function PublishedResults() {
  const qc = useQueryClient()
  const [page, setPage] = useState(1)
  const [deleteTarget, setDeleteTarget] = useState<ResultPublication | null>(null)

  const { data, isLoading } = useQuery({
    queryKey: ['publications', page],
    queryFn: () => resultService.listPublications({ page: String(page) }),
  })

  const deleteMut = useMutation({
    mutationFn: (id: string) => resultService.deletePublication(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['publications'] })
      setDeleteTarget(null)
      if (page > 1 && data?.results?.length === 1) setPage(page - 1)
    },
  })

  const openDelete = (p: ResultPublication) => {
    deleteMut.reset()
    setDeleteTarget(p)
  }

  if (isLoading) return <PageLoader />

  return (
    <div className="space-y-4">
      <h2 className="text-lg font-semibold text-gray-900">Published Results ({data?.count ?? 0})</h2>
      <div className="card">
        {!data?.results?.length ? (
          <EmptyState title="No published results" description="Process and publish an examination result." icon={FileCheck} />
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[820px]">
                <thead><tr>
                  <th className="table-header">Examination</th>
                  <th className="table-header">Version</th>
                  <th className="table-header">Grading</th>
                  <th className="table-header">Students</th>
                  <th className="table-header">Published</th>
                  <th className="table-header">Status</th>
                  <th className="table-header">Actions</th>
                </tr></thead>
                <tbody>
                  {data.results.map(p => (
                    <tr key={p.id} className="hover:bg-gray-50">
                      <td className="table-cell font-medium">{p.examination_name}</td>
                      <td className="table-cell">v{p.version_number}</td>
                      <td className="table-cell text-xs">{p.grading_version_name}</td>
                      <td className="table-cell">{p.student_count}</td>
                      <td className="table-cell text-xs text-gray-500">
                        {p.published_at ? new Date(p.published_at).toLocaleString() : '—'}
                      </td>
                      <td className="table-cell">
                        <span className={STATUS_COLORS[p.publication_status] ?? 'badge-gray'}>
                          {p.publication_status.replace(/_/g,' ')}
                        </span>
                      </td>
                      <td className="table-cell">
                        <div className="flex items-center gap-1">
                          <Link
                            to={`/publications/${p.id}`}
                            className="p-1.5 hover:bg-blue-50 rounded text-blue-600 inline-flex"
                            title="View publication"
                            aria-label={`View ${p.examination_name} v${p.version_number}`}
                          >
                            <Eye className="w-4 h-4" />
                          </Link>
                          <button
                            type="button"
                            onClick={() => openDelete(p)}
                            className="p-1.5 hover:bg-red-50 rounded text-red-600 inline-flex"
                            title="Delete publication"
                            aria-label={`Delete ${p.examination_name} v${p.version_number}`}
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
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

      <Modal
        open={!!deleteTarget}
        onClose={() => { if (!deleteMut.isPending) setDeleteTarget(null) }}
        title="Delete Publication"
        size="sm"
      >
        <div className="space-y-4">
          <p className="text-sm text-gray-700">
            Delete <span className="font-semibold">{deleteTarget?.examination_name}</span>{' '}
            version {deleteTarget?.version_number}?
          </p>
          <p className="text-xs text-gray-500">
            This also deletes its saved student results and cannot be undone.
          </p>
          {deleteMut.isError && (
            <p className="text-sm text-red-600">
              {apiErrorMessage(deleteMut.error, 'Could not delete publication. Please try again.')}
            </p>
          )}
          <div className="flex flex-col-reverse sm:flex-row sm:justify-end gap-3">
            <button
              type="button"
              onClick={() => setDeleteTarget(null)}
              disabled={deleteMut.isPending}
              className="btn-secondary"
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={() => deleteTarget && deleteMut.mutate(deleteTarget.id)}
              disabled={deleteMut.isPending}
              className="btn-danger"
            >
              {deleteMut.isPending ? 'Deleting…' : 'Delete'}
            </button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
