import { apiClient } from './client';
import { LoginCredentials, RegisterCredentials, LoginResponse, User } from '@/types/auth';

/**
 * Authentication API service
 */
class AuthService {
  /**
   * Login user and return JWT token
   */
  async login(credentials: LoginCredentials): Promise<LoginResponse> {
    const response = await apiClient.post<LoginResponse>('/auth/login', credentials);

    // Store the token in the API client
    if (response.data.access_token) {
      apiClient.setAuthToken(response.data.access_token);
      // Store username in localStorage for UI purposes
      localStorage.setItem('username', credentials.username);
    }

    return response.data;
  }

  /**
   * Register a new user and return JWT token
   */
  async register(credentials: RegisterCredentials): Promise<LoginResponse> {
    const response = await apiClient.post<LoginResponse>('/auth/register', credentials);

    // Store the token in the API client
    if (response.data.access_token) {
      apiClient.setAuthToken(response.data.access_token);
      // Store username in localStorage for UI purposes
      localStorage.setItem('username', credentials.username);
    }

    return response.data;
  }

  /**
   * Validate JWT token and return user context
   */
  async validateToken(): Promise<User> {
    const response = await apiClient.get<User>('/auth/validate');
    return response.data;
  }

  /**
   * Logout user (remove token)
   */
  async logout(): Promise<void> {
    apiClient.removeAuthToken();
    localStorage.removeItem('username');
  }
}

export const authService = new AuthService();

export default authService;