import { createBrowserRouter, Navigate } from 'react-router-dom';

// Layouts
import PublicLayout from '../layouts/PublicLayout';
import AdminLayout from '../layouts/AdminLayout';

// Public / Student Pages
import Home from '../pages/Home';
import StudentDashboard from '../pages/student/StudentDashboard';
import SubmitSignal from '../pages/student/SubmitSignal';
import MySignals from '../pages/student/MySignals';

// Admin Pages
import AdminLogin from '../pages/admin/AdminLogin';
import AdminDashboard from '../pages/admin/AdminDashboard';
import CandidateGroups from '../pages/admin/CandidateGroups';
import DetectedProblems from '../pages/admin/DetectedProblems';
import ProblemDetail from '../pages/admin/ProblemDetail';
import Analytics from '../pages/admin/Analytics';
import Settings from '../pages/admin/Settings';

export const router = createBrowserRouter([
  // Public / Student Routes
  {
    path: '/',
    element: <PublicLayout />,
    children: [
      { index: true, element: <Home /> },
      { path: 'student', element: <StudentDashboard /> },
      { path: 'student/submit', element: <SubmitSignal /> },
      { path: 'student/signals', element: <MySignals /> },
    ],
  },
  // Admin Login (standalone)
  {
    path: '/admin/login',
    element: <AdminLogin />,
  },
  // Admin App Routes
  {
    path: '/admin',
    element: <AdminLayout />,
    children: [
      { index: true, element: <AdminDashboard /> },
      { path: 'candidate-groups', element: <CandidateGroups /> },
      { path: 'problems', element: <DetectedProblems /> },
      { path: 'problems/:id', element: <ProblemDetail /> },
      { path: 'analytics', element: <Analytics /> },
      { path: 'settings', element: <Settings /> },
    ],
  },
  // Fallback / Catch-all
  {
    path: '*',
    element: <Navigate to="/" replace />,
  },
]);
