import { createContext, useContext, useMemo, useState } from 'react';
import api, { dataOf } from '../services/api';
const AuthContext = createContext(null);
export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => { try { return JSON.parse(sessionStorage.getItem('arth_user') || 'null'); } catch { return null; } });
  const login = async (email, password) => {
    const result = dataOf(await api.post('/api/auth/login', { email, password }));
    sessionStorage.setItem('arth_access_token', result.access_token);
    sessionStorage.setItem('arth_user', JSON.stringify(result.user));
    setUser(result.user);
  };
  const register = async (payload) => dataOf(await api.post('/api/auth/register', payload));
  const logout = async () => {
    try { if (sessionStorage.getItem('arth_access_token')) await api.post('/api/auth/logout'); } finally {
      sessionStorage.removeItem('arth_access_token'); sessionStorage.removeItem('arth_user'); setUser(null);
    }
  };
  const value = useMemo(() => ({ user, login, register, logout }), [user]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
export const useAuth = () => useContext(AuthContext);
