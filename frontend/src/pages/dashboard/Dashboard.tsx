import { useQuery } from '@tanstack/react-query'
import { Users, Building2, BookOpen, ClipboardList, FileCheck, TrendingUp } from 'lucide-react'
import { studentService } from '../../services/studentService'
import { academicsService } from '../../services/academicsService'
import { examService } from '../../services/examService'
import { resultService } from '../../services/resultService'
import { PageLoader } from '../../components/common/Loader'
import { Link } from 'react-router-dom'

function StatCard({ label, value, icon: Icon, color, to }: {
  label: string; value: number | string; icon: React.ComponentType<{ className?: string }>;
  color: string; to?: string
}) {
  const inner = (
    <div className="card p-4 sm:p-5 flex items-center gap-3 sm:gap-4 min-w-0 hover:shadow-md transition-shadow">
      <div className={`w-10 h-10 sm:w-12 sm:h-12 rounded-xl flex items-center justify-center flex-shrink-0 ${color}`}>
        <Icon className="w-5 h-5 sm:w-6 sm:h-6 text-white" />
      </div>
      <div className="min-w-0">
        <p className="text-xl sm:text-2xl font-bold text-gray-900 truncate">{value}</p>
        <p className="text-xs sm:text-sm text-gray-500 break-words">{label}</p>
      </div>
    </div>
  )
  return to ? <Link to={to}>{inner}</Link> : <div>{inner}</div>
}

export default function Dashboard() {
  const { data: students, isLoading: ls } = useQuery({
    queryKey: ['students', { page: 1 }],
    queryFn: () => studentService.list(),
  })
  const { data: classes, isLoading: lc } = useQuery({
    queryKey: ['classes'],
    queryFn: () => academicsService.getClasses(),
  })
  const { data: exams, isLoading: le } = useQuery({
    queryKey: ['examinations'],
    queryFn: () => examService.list(),
  })
  const { data: publications, isLoading: lp } = useQuery({
    queryKey: ['publications'],
    queryFn: () => resultService.listPublications(),
  })
  const { data: years } = useQuery({
    queryKey: ['academic-years', { status: 'ACTIVE' }],
    queryFn: () => academicsService.getYears({ status: 'ACTIVE' }),
  })

  if (ls || lc || le || lp) return <PageLoader />

  const activeYear = years?.results?.[0]
  const pendingExams = exams?.results?.filter(e => e.status === 'DRAFT' || e.status === 'SCHEDULED').length ?? 0

  return (
    <div className="space-y-6">
      {/* Active year banner */}
      {activeYear && (
        <div className="bg-blue-50 border border-blue-200 rounded-xl px-4 sm:px-5 py-3 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
          <div className="min-w-0">
            <p className="text-sm font-semibold text-blue-900">Active Academic Year</p>
            <p className="text-xs text-blue-700 break-words">{activeYear.name} &nbsp;·&nbsp; {activeYear.start_date} – {activeYear.end_date}</p>
          </div>
          <span className="badge-blue self-start sm:self-auto">Active</span>
        </div>
      )}

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <StatCard label="Total Students" value={students?.count ?? 0} icon={Users} color="bg-blue-500" to="/students" />
        <StatCard label="Total Classes" value={classes?.count ?? 0} icon={Building2} color="bg-indigo-500" to="/classes" />
        <StatCard label="Examinations" value={exams?.count ?? 0} icon={ClipboardList} color="bg-violet-500" to="/examinations" />
        <StatCard label="Published Results" value={publications?.count ?? 0} icon={FileCheck} color="bg-green-500" to="/publications" />
      </div>

      {/* Recent Examinations */}
      <div className="card">
        <div className="px-4 sm:px-5 py-4 border-b border-gray-100 flex items-center justify-between gap-3">
          <h2 className="font-semibold text-gray-900">Recent Examinations</h2>
          <Link to="/examinations" className="text-sm text-blue-600 hover:underline flex-shrink-0">View all</Link>
        </div>
        {!exams?.results?.length ? (
          <div className="p-8 text-center text-sm text-gray-400">No examinations yet</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[560px]">
              <thead>
                <tr>
                  <th className="table-header">Name</th>
                  <th className="table-header">Type</th>
                  <th className="table-header">Start Date</th>
                  <th className="table-header">Status</th>
                </tr>
              </thead>
              <tbody>
                {exams.results.slice(0, 5).map(e => (
                  <tr key={e.id} className="hover:bg-gray-50">
                    <td className="table-cell font-medium">{e.name}</td>
                    <td className="table-cell">{e.examination_type.replace('_',' ')}</td>
                    <td className="table-cell">{e.start_date}</td>
                    <td className="table-cell">
                      <span className={
                        e.status === 'PUBLISHED' ? 'badge-green' :
                        e.status === 'DRAFT' ? 'badge-gray' :
                        e.status === 'ONGOING' ? 'badge-blue' : 'badge-yellow'
                      }>{e.status}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Quick links */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
        {[
          { to: '/students', label: 'Register Student', icon: Users },
          { to: '/examinations', label: 'Create Examination', icon: ClipboardList },
          { to: '/marks', label: 'Enter Marks', icon: BookOpen },
          { to: '/results', label: 'Process Results', icon: TrendingUp },
          { to: '/grading', label: 'Manage Grading', icon: FileCheck },
          { to: '/audit', label: 'View Audit Logs', icon: Building2 },
        ].map(({ to, label, icon: Icon }) => (
          <Link
            key={to}
            to={to}
            className="card px-4 py-3 flex items-center gap-3 hover:shadow-md transition-shadow text-sm font-medium text-gray-700"
          >
            <Icon className="w-4 h-4 text-blue-500" />
            {label}
          </Link>
        ))}
      </div>
    </div>
  )
}
