import axios from 'axios';

// Create an axios instance with default configuration for authenticated requests
const api = axios.create({
  baseURL: 'http://localhost:8000', // Backend API base URL
  timeout: 10000, // 10 seconds timeout
});

// Request interceptor to add auth token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors globally if needed
api.interceptors.response.use(
  (response) => response,
  (error) => {
    // Handle global error cases here if needed
    return Promise.reject(error);
  }
);

// Create a separate instance for auth requests (no auth token needed)
const authApi = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 10000,
});

export { api, authApi };