import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, Search, Eye, Edit2, Users } from 'lucide-react'
import { Link } from 'react-router-dom'
import { studentService } from '../../services/studentService'
import { PageLoader, EmptyState, ErrorMessage } from '../../components/common/Loader'
import Pagination from '../../components/common/Pagination'
import Modal from '../../components/common/Modal'
import StudentForm from './StudentForm'
import type { Student } from '../../types'

export default function StudentList() {
  const qc = useQueryClient()
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [showCreate, setShowCreate] = useState(false)
  const [editing, setEditing] = useState<Student | null>(null)

  const { data, isLoading, error } = useQuery({
    queryKey: ['students', { page, search }],
    queryFn: () => studentService.list({ page: String(page), search }),
  })

  const deleteMut = useMutation({
    mutationFn: (id: string) => studentService.update(id, { status: 'INACTIVE' }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['students'] }),
  })

  if (isLoading) return <PageLoader />
  if (error) return <ErrorMessage message="Failed to load students." />

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <h2 className="text-lg font-semibold text-gray-900">Students ({data?.count ?? 0})</h2>
        <button onClick={() => setShowCreate(true)} className="btn-primary flex items-center justify-center gap-2 self-start sm:self-auto">
          <Plus className="w-4 h-4" /> Add Student
        </button>
      </div>

      <div className="card">
        <div className="p-4 border-b border-gray-100">
          <div className="relative max-w-sm w-full">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              value={search}
              onChange={e => { setSearch(e.target.value); setPage(1) }}
              placeholder="Search by name or admission no…"
              className="input-field pl-9"
            />
          </div>
        </div>

        {!data?.results?.length ? (
          <EmptyState title="No students found" description="Add your first student to get started." icon={Users} />
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[820px]">
                <thead>
                  <tr>
                    <th className="table-header">Admission No.</th>
                    <th className="table-header">Name</th>
                    <th className="table-header">Gender</th>
                    <th className="table-header">Status</th>
                    <th className="table-header">Enrolled In</th>
                    <th className="table-header">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {data.results.map(s => (
                    <tr key={s.id} className="hover:bg-gray-50">
                      <td className="table-cell font-mono text-xs">{s.admission_number}</td>
                      <td className="table-cell font-medium">{s.full_name}</td>
                      <td className="table-cell capitalize">{s.gender.toLowerCase()}</td>
                      <td className="table-cell">
                        <span className={s.status === 'ACTIVE' ? 'badge-green' : 'badge-gray'}>
                          {s.status}
                        </span>
                      </td>
                      <td className="table-cell text-xs text-gray-500">
                        {s.current_enrollment
                          ? `${s.current_enrollment.class_name} ${s.current_enrollment.section_name}`
                          : '—'}
                      </td>
                      <td className="table-cell">
                        <div className="flex items-center gap-2">
                          <Link to={`/students/${s.id}`} className="p-1.5 hover:bg-blue-50 rounded text-blue-600">
                            <Eye className="w-4 h-4" />
                          </Link>
                          <button onClick={() => setEditing(s)} className="p-1.5 hover:bg-gray-100 rounded text-gray-600">
                            <Edit2 className="w-4 h-4" />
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

      <Modal open={showCreate} onClose={() => setShowCreate(false)} title="Register Student">
        <StudentForm
          onSuccess={() => { setShowCreate(false); qc.invalidateQueries({ queryKey: ['students'] }) }}
          onCancel={() => setShowCreate(false)}
        />
      </Modal>
      <Modal open={!!editing} onClose={() => setEditing(null)} title="Edit Student">
        <StudentForm
          student={editing ?? undefined}
          onSuccess={() => { setEditing(null); qc.invalidateQueries({ queryKey: ['students'] }) }}
          onCancel={() => setEditing(null)}
        />
      </Modal>
    </div>
  )
}
