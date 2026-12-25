import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { ScrollText } from 'lucide-react'
import { auditService } from '../../services/resultService'
import { PageLoader, EmptyState } from '../../components/common/Loader'
import Pagination from '../../components/common/Pagination'

export default function AuditLogs() {
  const [page, setPage] = useState(1)
  const [action, setAction] = useState('')
  const { data, isLoading } = useQuery({
    queryKey: ['audit-logs', page, action],
    queryFn: () => auditService.list({ page: String(page), ...(action ? { action } : {}) }),
  })

  if (isLoading) return <PageLoader />

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <h2 className="text-lg font-semibold text-gray-900">Audit Logs ({data?.count ?? 0})</h2>
        <select value={action} onChange={e => { setAction(e.target.value); setPage(1) }} className="input-field w-full sm:w-44">
          <option value="">All actions</option>
          {['CREATE','UPDATE','DELETE','ENROLL','TRANSFER','MARK_UPDATE','GRACE','CORRECTION','PUBLISH','RECALCULATE'].map(a => (
            <option key={a} value={a}>{a.replace(/_/g,' ')}</option>
          ))}
        </select>
      </div>
      <div className="card">
        {!data?.results?.length ? (
          <EmptyState title="No audit logs" description="Actions will be recorded here." icon={ScrollText} />
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[760px]">
                <thead><tr>
                  <th className="table-header">Time</th>
                  <th className="table-header">User</th>
                  <th className="table-header">Action</th>
                  <th className="table-header">Entity</th>
                  <th className="table-header">Reason</th>
                </tr></thead>
                <tbody>
                  {data.results.map(log => (
                    <tr key={log.id} className="hover:bg-gray-50">
                      <td className="table-cell text-xs text-gray-500 whitespace-nowrap">
                        {new Date(log.created_at).toLocaleString()}
                      </td>
                      <td className="table-cell">{log.username ?? log.user ?? '—'}</td>
                      <td className="table-cell">
                        <span className="badge-blue">{log.action}</span>
                      </td>
                      <td className="table-cell text-xs">
                        {log.entity_type}: {log.entity_id.slice(0, 8)}…
                      </td>
                      <td className="table-cell text-xs text-gray-500">{log.reason || '—'}</td>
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
