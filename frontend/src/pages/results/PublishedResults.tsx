import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { FileCheck, Eye } from 'lucide-react'
import { Link } from 'react-router-dom'
import { resultService } from '../../services/resultService'
import { PageLoader, EmptyState } from '../../components/common/Loader'
import Pagination from '../../components/common/Pagination'

const STATUS_COLORS: Record<string, string> = {
  PUBLISHED: 'badge-green', DRAFT: 'badge-gray',
  SUPERSEDED: 'badge-yellow', REQUIRES_RECALCULATION: 'badge-red',
}

export default function PublishedResults() {
  const [page, setPage] = useState(1)
  const { data, isLoading } = useQuery({
    queryKey: ['publications', page],
    queryFn: () => resultService.listPublications({ page: String(page) }),
  })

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
                        <Link to={`/publications/${p.id}`} className="p-1.5 hover:bg-blue-50 rounded text-blue-600 inline-flex">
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
    </div>
  )
}
