import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AuthProvider } from './contexts/AuthContext'
import { ProtectedRoute, GuestRoute } from './routes/AppRoutes'
import DashboardLayout from './components/layout/DashboardLayout'

// Pages
import Login from './pages/auth/Login'
import Dashboard from './pages/dashboard/Dashboard'
import StudentList from './pages/students/StudentList'
import StudentDetails from './pages/students/StudentDetails'
import Academics from './pages/academics/Academics'
import Subjects from './pages/subjects/Subjects'
import ExamList from './pages/examinations/ExamList'
import ExamDetails from './pages/examinations/ExamDetails'
import MarksEntry from './pages/marks/MarksEntry'
import GraceCorrections from './pages/marks/GraceCorrections'
import GradingCriteria from './pages/grading/GradingCriteria'
import ResultProcessing from './pages/results/ResultProcessing'
import PublishedResults from './pages/results/PublishedResults'
import ResultDetails from './pages/results/ResultDetails'
import SupplementaryExams from './pages/supplementary/SupplementaryExams'
import AuditLogs from './pages/audit/AuditLogs'
import Settings from './pages/settings/Settings'
import Users from './pages/users/Users'

function NotFound() {
  return (
    <div className="flex flex-col items-center justify-center h-64 text-gray-500">
      <p className="text-4xl font-bold mb-2">404</p>
      <p className="text-sm">Page not found</p>
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Guest-only routes */}
          <Route element={<GuestRoute />}>
            <Route path="/login" element={<Login />} />
          </Route>

          {/* Protected routes */}
          <Route element={<ProtectedRoute />}>
            <Route element={<DashboardLayout />}>
              <Route path="/" element={<Dashboard />} />
              <Route path="/students" element={<StudentList />} />
              <Route path="/students/:id" element={<StudentDetails />} />
              <Route path="/academics" element={<Academics />} />
              <Route path="/classes" element={<Academics />} />
              <Route path="/subjects" element={<Subjects />} />
              <Route path="/examinations" element={<ExamList />} />
              <Route path="/examinations/:id" element={<ExamDetails />} />
              <Route path="/marks" element={<MarksEntry />} />
              <Route path="/grace" element={<GraceCorrections />} />
              <Route path="/grading" element={<GradingCriteria />} />
              <Route path="/results" element={<ResultProcessing />} />
              <Route path="/publications" element={<PublishedResults />} />
              <Route path="/publications/:id" element={<ResultDetails />} />
              <Route path="/supplementary" element={<SupplementaryExams />} />
              <Route path="/audit" element={<AuditLogs />} />
              <Route path="/users" element={<Users />} />
              <Route path="/settings" element={<Settings />} />
              <Route path="*" element={<NotFound />} />
            </Route>
          </Route>
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  )
}
