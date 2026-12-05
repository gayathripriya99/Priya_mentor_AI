import { Navigate, Outlet } from "react-router-dom";
import { getToken } from "../utils/auth";

const ProtectedRoute = () => {
  return getToken() ? <Outlet /> : <Navigate to="/login" replace />;
};

export default ProtectedRoute;