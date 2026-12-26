import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, User, Clock } from 'lucide-react'
import { studentService } from '../../services/studentService'
import { PageLoader, ErrorMessage } from '../../components/common/Loader'

export default function StudentDetails() {
  const { id } = useParams<{ id: string }>()
  const { data: student, isLoading, error } = useQuery({
    queryKey: ['student', id],
    queryFn: () => studentService.get(id!),
    enabled: !!id,
  })
  const { data: enrollments } = useQuery({
    queryKey: ['enrollments', id],
    queryFn: () => studentService.enrollments(id!),
    enabled: !!id,
  })
  const { data: sectionHistory = [] } = useQuery({
    queryKey: ['section-history', id],
    queryFn: () => studentService.sectionHistory(id!),
    enabled: !!id,
  })

  if (isLoading) return <PageLoader />
  if (error || !student) return <ErrorMessage message="Student not found." />

  const current = student.current_enrollment
  const formatPlace = (klass: string | null, section: string | null) =>
    klass || section ? `${klass ?? '—'} / ${section ?? '—'}` : '—'

  return (
    <div className="space-y-5 max-w-3xl">
      <Link to="/students" className="flex items-center gap-2 text-sm text-gray-500 hover:text-gray-900">
        <ArrowLeft className="w-4 h-4" /> Back to Students
      </Link>

      <div className="card p-4 sm:p-6">
        <div className="flex items-center gap-4 mb-6">
          <div className="w-14 h-14 bg-blue-100 rounded-full flex items-center justify-center flex-shrink-0">
            <User className="w-7 h-7 text-blue-600" />
          </div>
          <div className="min-w-0">
            <h2 className="text-xl font-bold text-gray-900 break-words">{student.full_name}</h2>
            <p className="text-sm text-gray-500">{student.admission_number}</p>
            <span className={student.status === 'ACTIVE' ? 'badge-green' : 'badge-gray'}>{student.status}</span>
          </div>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-3 text-sm">
          {[
            ['Date of Birth', student.date_of_birth],
            ['Gender', student.gender],
            ['Guardian', student.guardian_name],
            ['Contact', student.guardian_contact],
            [
              'Current Class & Section',
              current
                ? `${current.academic_year_name} · ${current.class_name} / ${current.section_name}`
                : 'Not enrolled',
            ],
          ].map(([k, v]) => (
            <div key={k}>
              <span className="text-gray-500">{k}</span>
              <p className="font-medium text-gray-900 mt-0.5">{v}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <div className="px-4 sm:px-5 py-4 border-b border-gray-100">
          <h3 className="font-semibold text-gray-900">Enrollment History</h3>
        </div>
        {!enrollments?.length ? (
          <p className="p-6 text-sm text-gray-400 text-center">No enrollment records</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[700px]">
              <thead>
                <tr>
                  <th className="table-header">Academic Year</th>
                  <th className="table-header">Class</th>
                  <th className="table-header">Section</th>
                  <th className="table-header">Start</th>
                  <th className="table-header">End</th>
                  <th className="table-header">Status</th>
                </tr>
              </thead>
              <tbody>
                {enrollments.map(e => (
                  <tr key={e.id} className="hover:bg-gray-50">
                    <td className="table-cell">{e.academic_year_name}</td>
                    <td className="table-cell">{e.class_name}</td>
                    <td className="table-cell">{e.section_name}</td>
                    <td className="table-cell">{e.start_date}</td>
                    <td className="table-cell">{e.end_date ?? '—'}</td>
                    <td className="table-cell">
                      <span className={e.enrollment_status === 'ACTIVE' ? 'badge-green' : 'badge-gray'}>
                        {e.enrollment_status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div className="card">
        <div className="px-4 sm:px-5 py-4 border-b border-gray-100 flex items-center gap-2">
          <Clock className="w-4 h-4 text-gray-500" />
          <h3 className="font-semibold text-gray-900">Section Change History</h3>
        </div>
        {!sectionHistory.length ? (
          <p className="p-6 text-sm text-gray-400 text-center">No section changes recorded</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[780px]">
              <thead>
                <tr>
                  <th className="table-header">Effective Date</th>
                  <th className="table-header">Changed By</th>
                  <th className="table-header">Action</th>
                  <th className="table-header">From</th>
                  <th className="table-header">To</th>
                  <th className="table-header">Reason</th>
                </tr>
              </thead>
              <tbody>
                {sectionHistory.map(h => (
                  <tr key={h.id} className="hover:bg-gray-50">
                    <td
                      className="table-cell text-xs text-gray-500 whitespace-nowrap"
                      title={new Date(h.changed_at).toLocaleString()}
                    >
                      {h.effective_date || new Date(h.changed_at).toLocaleDateString()}
                    </td>
                    <td className="table-cell">{h.changed_by ?? '—'}</td>
                    <td className="table-cell">
                      <span className={h.action === 'TRANSFER' ? 'badge-blue' : 'badge-gray'}>
                        {h.action}
                      </span>
                    </td>
                    <td className="table-cell text-sm">
                      {h.from_class || h.from_section ? formatPlace(h.from_class, h.from_section) : '—'}
                    </td>
                    <td className="table-cell text-sm">
                      {formatPlace(h.to_class, h.to_section)}
                    </td>
                    <td className="table-cell text-xs text-gray-500">{h.reason || '—'}</td>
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
