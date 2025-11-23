import axios from 'axios';

const API_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000/api/';

const API = axios.create({
    baseURL: API_URL,
});

// Request Interceptor: Attaches token to every request
API.interceptors.request.use((config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

// Response Interceptor: Handles 401 errors globally
API.interceptors.response.use(
  (response) => response,
  (error) => {
    // If the token is invalid or expired (401 Unauthorized)
    if (error.response && error.response.status === 401) {
      console.warn("Token expired or invalid. Logging out...");
      
      // Clear storage
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      
      // Force reload to return to Login screen
      // We check if we are not already on the login screen to avoid loops
      if (window.location.pathname !== '/') {
         window.location.href = '/';
      } else {
         window.location.reload();
      }
    }
    return Promise.reject(error);
  }
);

export default API;