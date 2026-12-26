import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { ScrollText } from 'lucide-react'
import { auditService } from '../../services/resultService'
import { PageLoader, EmptyState } from '../../components/common/Loader'
import Pagination from '../../components/common/Pagination'
import type { AuditLog } from '../../types'

function formatValue(value: unknown): string {
  if (value === null || value === undefined || value === '') return '—'
  if (typeof value === 'object') return JSON.stringify(value)
  return String(value)
}

function auditSummary(log: AuditLog): string {
  const oldData = log.old_data ?? {}
  const newData = log.new_data ?? {}
  const hasPlace = oldData.section !== undefined || newData.section !== undefined
    || oldData.academic_class !== undefined || newData.academic_class !== undefined
  if (hasPlace) {
    const formatPlace = (data: Record<string, unknown>) => {
      const klass = data.class_name ?? data.academic_class_name ?? data.academic_class
      const section = data.section_name ?? data.section
      if (klass === undefined && section === undefined) return '—'
      const klassText = klass !== undefined ? String(klass) : '—'
      const sectionText = section !== undefined ? String(section) : '—'
      return `${klassText} / ${sectionText}`
    }
    const from = formatPlace(oldData)
    const to = formatPlace(newData)
    if (from === '—' && to === '—') return '—'
    return from === '—' ? to : `${from} → ${to}`
  }
  const keys = Array.from(new Set([...Object.keys(oldData), ...Object.keys(newData)]))
    .filter(key => JSON.stringify(oldData[key]) !== JSON.stringify(newData[key]))
  if (!keys.length) return '—'
  return keys.slice(0, 2).map(key => {
    if (oldData[key] !== undefined && newData[key] !== undefined) {
      return `${key}: ${formatValue(oldData[key])} → ${formatValue(newData[key])}`
    }
    return `${key}: ${formatValue(newData[key] ?? oldData[key])}`
  }).join('; ') + (keys.length > 2 ? '…' : '')
}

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
                  <th className="table-header">Details</th>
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
                      <td className="table-cell text-xs text-gray-600 max-w-xs break-words">
                        {auditSummary(log)}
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
