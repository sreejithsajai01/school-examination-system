import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, User } from 'lucide-react'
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

  if (isLoading) return <PageLoader />
  if (error || !student) return <ErrorMessage message="Student not found." />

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
    </div>
  )
}
