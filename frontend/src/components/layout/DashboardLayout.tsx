import { Outlet, useLocation } from 'react-router-dom'
import Sidebar from './Sidebar'
import { Bell } from 'lucide-react'
import { useAuth } from '../../contexts/AuthContext'

function breadcrumb(pathname: string) {
  const map: Record<string, string> = {
    '/': 'Dashboard', '/students': 'Students', '/academics': 'Academic Years',
    '/classes': 'Classes & Sections', '/subjects': 'Subjects',
    '/examinations': 'Examinations', '/marks': 'Marks Entry',
    '/grace': 'Grace Marks & Corrections',
    '/grading': 'Grading Criteria', '/results': 'Result Processing',
    '/publications': 'Published Results', '/supplementary': 'Supplementary Exams',
    '/audit': 'Audit Logs', '/users': 'Users & Teachers', '/settings': 'Settings',
  }
  return map[pathname] ?? 'Page'
}

export default function DashboardLayout() {
  const { user } = useAuth()
  const location = useLocation()
  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar />
      <div className="flex-1 ml-64 flex flex-col min-h-screen overflow-hidden">
        {/* Top bar */}
        <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between flex-shrink-0">
          <div>
            <h1 className="text-lg font-semibold text-gray-900">{breadcrumb(location.pathname)}</h1>
            <p className="text-xs text-gray-500 mt-0.5">School Examination Management System</p>
          </div>
          <div className="flex items-center gap-4">
            <button className="relative p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg">
              <Bell className="w-5 h-5" />
            </button>
            <div className="flex items-center gap-2 text-sm">
              <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center">
                <span className="text-xs font-bold text-white">
                  {user?.username?.charAt(0).toUpperCase()}
                </span>
              </div>
              <span className="font-medium text-gray-700">{user?.full_name || user?.username}</span>
            </div>
          </div>
        </header>
        {/* Main content */}
        <main className="flex-1 overflow-y-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
