import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import LearningWorkspace from "./pages/LearningWorkspace";
import LearningLayout from "./layouts/LearningLayout";
import Login from "./pages/Login";
import AdminDashboard from "./pages/AdminDashboard";
import ProtectedRoute from "./components/ProtectedRoute";
import RoleRoute from "./components/RoleRoute";
import CoursesPage from "./pages/CoursesPage"
import ProgressPage from "./pages/ProgressPage";
import MyLearningPage from "./pages/MyLearningPage";

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />

          <Route element={<ProtectedRoute />}>
            <Route element={<RoleRoute allowedRoles={["user"]} />}>
              <Route element={<LearningLayout />}>
  <Route path="/" element={<LearningWorkspace />} />
  <Route path="/chat" element={<LearningWorkspace />} />
    <Route path="/learning" element={<MyLearningPage />} />
  <Route path="/courses" element={<CoursesPage />} />
  <Route path="/progress" element={<ProgressPage />} />
</Route>
            </Route>

            <Route element={<RoleRoute allowedRoles={["admin"]} />}>
              <Route path="/admin" element={<AdminDashboard />} />
            </Route>
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
