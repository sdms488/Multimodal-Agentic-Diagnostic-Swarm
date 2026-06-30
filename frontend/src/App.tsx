import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext';
import Layout from './components/Layout';

import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Machines from './pages/Machines';
import MachineDetail from './pages/MachineDetail';
import Upload from './pages/Upload';
import Diagnosis from './pages/Diagnosis';
import Chat from './pages/Chat';
import Reports from './pages/Reports';
import ReportViewer from './pages/ReportViewer';
import Analytics from './pages/Analytics';
import MaintenanceDashboard from './pages/MaintenanceDashboard';
import MachineHistory from './pages/MachineHistory';
import Notifications from './pages/Notifications';
import Settings from './pages/Settings';

function AnimatedPage({ children }: { children: React.ReactNode }) {
  return (
    <div className="animate-in fade-in slide-in-from-bottom-4 duration-350 ease-out">
      {children}
    </div>
  );
}

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, booting } = useAuth();
  if (booting) return null;
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }
      >
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route
          path="dashboard"
          element={
            <AnimatedPage>
              <Dashboard />
            </AnimatedPage>
          }
        />
        <Route
          path="machines"
          element={
            <AnimatedPage>
              <Machines />
            </AnimatedPage>
          }
        />
        <Route
          path="machines/:id"
          element={
            <AnimatedPage>
              <MachineDetail />
            </AnimatedPage>
          }
        />
        <Route
          path="upload"
          element={
            <AnimatedPage>
              <Upload />
            </AnimatedPage>
          }
        />
        <Route
          path="diagnosis"
          element={
            <AnimatedPage>
              <Diagnosis />
            </AnimatedPage>
          }
        />
        <Route
          path="chat"
          element={
            <AnimatedPage>
              <Chat />
            </AnimatedPage>
          }
        />
        <Route
          path="reports"
          element={
            <AnimatedPage>
              <Reports />
            </AnimatedPage>
          }
        />
        <Route
          path="reports/:id"
          element={
            <AnimatedPage>
              <ReportViewer />
            </AnimatedPage>
          }
        />
        <Route
          path="analytics"
          element={
            <AnimatedPage>
              <Analytics />
            </AnimatedPage>
          }
        />
        <Route
          path="maintenance"
          element={
            <AnimatedPage>
              <MaintenanceDashboard />
            </AnimatedPage>
          }
        />
        <Route
          path="machines/:id/history"
          element={
            <AnimatedPage>
              <MachineHistory />
            </AnimatedPage>
          }
        />
        <Route
          path="notifications"
          element={
            <AnimatedPage>
              <Notifications />
            </AnimatedPage>
          }
        />
        <Route
          path="settings"
          element={
            <AnimatedPage>
              <Settings />
            </AnimatedPage>
          }
        />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
