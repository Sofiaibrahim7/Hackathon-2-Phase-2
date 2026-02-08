'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { api, authApi } from '../services/api';

// Custom hook for authentication
export const useAuth = () => {
  const [isAuthenticated, setIsAuthenticated] = useState<boolean | null>(null);
  const [user, setUser] = useState<any>(null);
  const router = useRouter();

  // Check authentication status
  useEffect(() => {
    const checkAuth = async () => {
      const token = localStorage.getItem('token');
      if (!token) {
        setIsAuthenticated(false);
        return;
      }

      try {
        const response = await authApi.get('/auth/validate', {
          headers: { Authorization: `Bearer ${token}` },
        });

        setUser(response.data);
        setIsAuthenticated(true);
      } catch (error) {
        localStorage.removeItem('token');
        setIsAuthenticated(false);
      }
    };

    checkAuth();
  }, []);

  const login = async (username: string, password: string) => {
    try {
      const response = await authApi.post('/auth/login', {
        username,
        password,
      });

      localStorage.setItem('token', response.data.access_token);
      setIsAuthenticated(true);

      // Get user info after login
      const userInfo = await authApi.get('/auth/validate', {
        headers: { Authorization: `Bearer ${response.data.access_token}` },
      });

      setUser(userInfo.data);
      return { success: true };
    } catch (error: any) {
      return {
        success: false,
        error: error.response?.data?.detail || 'Login failed'
      };
    }
  };

  const register = async (username: string, email: string, password: string) => {
    try {
      const response = await authApi.post('/auth/register', {
        username,
        email,
        password,
      });

      localStorage.setItem('token', response.data.access_token);
      setIsAuthenticated(true);

      // Get user info after registration
      const userInfo = await authApi.get('/auth/validate', {
        headers: { Authorization: `Bearer ${response.data.access_token}` },
      });

      setUser(userInfo.data);
      return { success: true };
    } catch (error: any) {
      return {
        success: false,
        error: error.response?.data?.detail || 'Registration failed'
      };
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    setIsAuthenticated(false);
    setUser(null);
    router.push('/login');
  };

  return {
    isAuthenticated,
    user,
    login,
    register,
    logout,
  };
};