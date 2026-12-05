import { createContext, useContext, useState } from "react";
import api from "../services/api";
import { saveAuth, getUser, clearAuth } from "../utils/auth";

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(getUser());

  const login = async (email, password) => {
    const response = await api.post("/api/auth/login", { email, password });
    saveAuth(response.data);
    setUser(response.data.user);
    return response.data;
  };

  const register = async (full_name, email, password) => {
    const response = await api.post("/api/auth/register", {
      full_name, email, password
    });
    saveAuth(response.data);
    setUser(response.data.user);
    return response.data;
  };

  const logout = () => {
    clearAuth();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
