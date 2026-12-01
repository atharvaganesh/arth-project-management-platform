import axios from 'axios';
const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000', headers: { 'Content-Type': 'application/json' } });
api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('arth_access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});
api.interceptors.response.use((response) => response, (error) => {
  if (error.response?.status === 401) {
    sessionStorage.removeItem('arth_access_token');
    sessionStorage.removeItem('arth_user');
    if (!window.location.pathname.startsWith('/login') && !window.location.pathname.startsWith('/register')) window.location.assign('/login');
  }
  return Promise.reject(error);
});
export const dataOf = (response) => response.data.data;
export const errorMessage = (error) => error.response?.data?.detail || error.response?.data?.message || error.message || 'Something went wrong';
export default api;
