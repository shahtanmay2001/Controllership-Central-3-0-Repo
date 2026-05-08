import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from '@/context/AuthContext'
import { ProtectedRoute } from '@/components/ProtectedRoute'
import { AppLayout } from '@/components/AppLayout'
import { Toaster } from '@/components/ui/toaster'
import LoginPage from '@/pages/LoginPage'
import DashboardPage from '@/pages/DashboardPage'
import ActivitiesPage from '@/pages/ActivitiesPage'
import MasterDataPage from '@/pages/MasterDataPage'
import WorkTransitionsPage from '@/pages/WorkTransitionsPage'
import IssuesPage from '@/pages/IssuesPage'
import MECPage from '@/pages/MECPage'
import RequestsPage from '@/pages/RequestsPage'
import ReportsPage from '@/pages/ReportsPage'
import AdminPage from '@/pages/AdminPage'

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path='/login' element={<LoginPage />} />
          <Route element={<ProtectedRoute />}>
            <Route element={<AppLayout />}>
              <Route path='/' element={<Navigate to='/dashboard' replace />} />
              <Route path='/dashboard' element={<DashboardPage />} />
              <Route path='/activities' element={<ActivitiesPage />} />
              <Route path='/master-data' element={<MasterDataPage />} />
              <Route path='/work-transitions' element={<WorkTransitionsPage />} />
              <Route path='/issues' element={<IssuesPage />} />
              <Route path='/mec' element={<MECPage />} />
              <Route path='/requests' element={<RequestsPage />} />
              <Route path='/reports' element={<ReportsPage />} />
              <Route path='/admin' element={<AdminPage />} />
            </Route>
          </Route>
          <Route path='*' element={<Navigate to='/dashboard' replace />} />
        </Routes>
      </BrowserRouter>
      <Toaster />
    </AuthProvider>
  )
}

export default App
