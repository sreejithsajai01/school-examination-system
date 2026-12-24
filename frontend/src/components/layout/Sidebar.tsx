import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard, Users, Calendar, Building2, BookOpen,
  ClipboardList, PenLine, Scale, Award, BarChart2, FileCheck,
  RefreshCw, ScrollText, Settings, LogOut, UserCog
} from 'lucide-react'
import { useAuth } from '../../contexts/AuthContext'
import schoolLogo from '../../assets/school.png'

const nav = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/students', icon: Users, label: 'Students' },
  { to: '/academics', icon: Calendar, label: 'Academic Years' },
  { to: '/classes', icon: Building2, label: 'Classes & Sections' },
  { to: '/subjects', icon: BookOpen, label: 'Subjects' },
  { to: '/examinations', icon: ClipboardList, label: 'Examinations' },
  { to: '/marks', icon: PenLine, label: 'Marks Entry' },
  { to: '/grace', icon: Scale, label: 'Grace & Corrections' },
  { to: '/grading', icon: Award, label: 'Grading Criteria' },
  { to: '/results', icon: BarChart2, label: 'Result Processing' },
  { to: '/publications', icon: FileCheck, label: 'Published Results' },
  { to: '/supplementary', icon: RefreshCw, label: 'Supplementary Exams' },
  { to: '/audit', icon: ScrollText, label: 'Audit Logs' },
  { to: '/users', icon: UserCog, label: 'Users & Teachers', adminOnly: true },
  { to: '/settings', icon: Settings, label: 'Settings' },
]

export default function Sidebar() {
  const { user, logout } = useAuth()
  const visibleNav = nav.filter(item => !('adminOnly' in item) || user?.role === 'ADMIN')
  return (
    <aside className="w-64 bg-white border-r border-gray-200 flex flex-col h-screen fixed left-0 top-0 z-30">
      {/* Logo */}
      <div className="px-6 py-5 border-b border-gray-100">
        <div className="flex items-center gap-3">
          <img src={schoolLogo} alt="School Logo" className="w-9 h-9 rounded-lg object-cover" />
          <div>
            <p className="text-sm font-bold text-gray-900 leading-tight">School Exam</p>
            <p className="text-xs text-gray-500">Management System</p>
          </div>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 overflow-y-auto py-4 px-3">
        {visibleNav.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg mb-0.5 text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-blue-50 text-blue-700'
                  : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
              }`
            }
          >
            <Icon className="w-4 h-4 flex-shrink-0" />
            {label}
          </NavLink>
        ))}
      </nav>

      {/* User */}
      <div className="px-4 py-4 border-t border-gray-100">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-8 h-8 bg-gray-200 rounded-full flex items-center justify-center">
            <span className="text-xs font-bold text-gray-600">
              {user?.username?.charAt(0).toUpperCase() ?? 'U'}
            </span>
          </div>
          <div className="min-w-0">
            <p className="text-sm font-medium text-gray-900 truncate">{user?.username}</p>
            <p className="text-xs text-gray-500 truncate">{user?.role}</p>
          </div>
        </div>
        <button
          onClick={logout}
          className="w-full flex items-center gap-2 px-3 py-2 text-sm text-red-600 hover:bg-red-50 rounded-lg transition-colors"
        >
          <LogOut className="w-4 h-4" />
          Sign out
        </button>
      </div>
    </aside>
  )
}
