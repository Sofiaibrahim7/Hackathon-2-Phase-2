# Frontend-Backend Integration Guide

## Overview
This document outlines the integration points between the frontend and backend for the full-stack web application. It covers API consumption, authentication flow, and data synchronization patterns.

## Architecture
- **Frontend**: React/Vue.js application (SPA)
- **Backend**: REST API with JWT authentication
- **Communication**: HTTP/HTTPS requests with JSON payloads
- **Environment**: Separate configurations for development, staging, and production

## API Base URLs
- **Development**: `http://localhost:8080/api`
- **Staging**: `https://staging-api.yourapp.com/v1`
- **Production**: `https://api.yourapp.com/v1`

## Authentication Flow

### 1. User Registration
```
Frontend → Backend POST /auth/register
Frontend ← Backend 201 Created (user data)
```

### 2. User Login
```
Frontend → Backend POST /auth/login (email, password)
Frontend ← Backend 200 OK (token, refresh_token, user data)
Frontend → Store tokens in secure storage (localStorage/sessionStorage/secure cookie)
```

### 3. API Requests with Authentication
```
Frontend → Backend (Any protected endpoint)
    Headers: Authorization: Bearer {stored_token}
Frontend ← Backend Response or 401 if token expired
```

### 4. Token Refresh
```
Frontend → Backend POST /auth/refresh (refresh_token)
Frontend ← Backend 200 OK (new token, new refresh_token)
Frontend → Update stored tokens
```

### 5. Logout
```
Frontend → Backend POST /auth/logout
Frontend ← Backend 204 No Content
Frontend → Clear stored tokens and redirect to login
```

## State Management

### Authentication State
- Maintain authentication state in frontend state management (Redux/Zustand/Pinia)
- Include: isAuthenticated, user data, token expiration
- Handle token expiration automatically with refresh logic

### Task State
- Cache user's tasks in frontend state after fetching
- Implement optimistic updates for better UX
- Invalidate cache after mutations (create/update/delete)

## API Consumption Patterns

### HTTP Client Configuration
```javascript
// Example axios configuration
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle token refresh
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      // Attempt token refresh
      const refreshToken = localStorage.getItem('refreshToken');
      try {
        const response = await axios.post(`${API_BASE_URL}/auth/refresh`, {
          refresh_token: refreshToken
        });

        localStorage.setItem('token', response.data.token);
        localStorage.setItem('refreshToken', response.data.refresh_token);

        originalRequest.headers.Authorization = `Bearer ${response.data.token}`;
        return apiClient(originalRequest);
      } catch (refreshError) {
        // Redirect to login if refresh fails
        localStorage.removeItem('token');
        localStorage.removeItem('refreshToken');
        window.location.href = '/login';
      }
    }

    return Promise.reject(error);
  }
);
```

### Error Handling
- Display user-friendly error messages for common errors
- Handle network errors gracefully
- Log technical errors for debugging
- Implement retry mechanisms for transient failures

## Component Integration Points

### Authentication Components
- **Login Form**: Calls `/auth/login`, handles response
- **Registration Form**: Calls `/auth/register`, handles response
- **Protected Routes**: Checks auth state before allowing access

### Task Management Components
- **Task List**: Calls `/tasks` GET, displays paginated results
- **Task Form**: Calls `/tasks` POST (create) or PUT (update)
- **Task Item**: Displays task data, provides edit/delete actions
- **Task Filters**: Uses query parameters for `/tasks` filtering

## Data Synchronization

### Real-time Updates (Optional)
- WebSocket connection for live task updates (if implemented)
- Polling mechanism for periodic updates (fallback)
- Event-driven updates for collaborative features

### Offline Support (Optional)
- Local storage of tasks for offline access
- Sync queue for pending operations
- Conflict resolution strategy

## Environment Configuration

### Frontend Environment Variables
```
REACT_APP_API_BASE_URL=your_api_base_url
REACT_APP_JWT_TOKEN_EXPIRY_BUFFER=300 (seconds before expiry to refresh)
```

### Backend Environment Variables (Reference for integration)
```
JWT_SECRET=your_jwt_secret
JWT_EXPIRES_IN=1h
REFRESH_TOKEN_EXPIRES_IN=7d
DATABASE_URL=your_database_connection_string
```

## Testing Considerations

### Integration Testing
- Mock API responses for frontend testing
- End-to-end tests covering authentication flow
- Test token refresh scenarios
- Test error handling paths

### Security Testing
- Verify JWT token validation
- Test authorization (user can't access other users' data)
- Test CSRF/XSS protections
- Verify secure token storage

## Performance Optimization

### Caching Strategies
- Cache user profile data after login
- Cache static reference data
- Implement smart cache invalidation

### Loading States
- Show loading indicators for API calls
- Implement skeleton screens
- Optimize initial load with code splitting

## Monitoring and Logging

### Frontend Logging
- Track API call performance
- Monitor error rates
- Log user interaction patterns for analytics

### Backend Integration Points
- API response time monitoring
- Error rate tracking
- Usage analytics

## Deployment Considerations

### CORS Configuration
- Backend should allow frontend origin(s)
- Include credentials if using cookies for auth

### Reverse Proxy Setup
- Configure proxy for API requests in production builds
- SSL termination handling

## Common Integration Issues and Solutions

### Issue: Token Expiration During Long Sessions
**Solution**: Implement automatic token refresh before expiration

### Issue: Cross-Origin Requests
**Solution**: Configure CORS headers on backend appropriately

### Issue: Stale Data After Updates
**Solution**: Implement cache invalidation after mutations

### Issue: Slow API Responses
**Solution**: Implement loading states and consider pagination

## API Response Handling

### Success Responses
```javascript
// Standard success response format
{
  data: {...}, // Actual response data
  // or direct data depending on endpoint
}
```

### Error Responses
```javascript
// Standard error response format
{
  error: {
    code: "ERROR_CODE",
    message: "User-friendly message",
    details: {...} // Optional detailed error information
  }
}
```

### Pagination Responses
```javascript
// For paginated endpoints
{
  data: [...], // Array of items
  pagination: {
    page: 1,
    limit: 10,
    total: 100,
    pages: 10
  }
}
```

## Security Best Practices

### Token Storage
- Use httpOnly cookies for better security (if applicable)
- If using localStorage, implement XSS protection
- Never expose tokens in URLs

### Request Validation
- Validate data before sending to backend
- Sanitize user inputs
- Implement proper error handling

### Network Security
- Always use HTTPS in production
- Implement CSRF protection
- Validate CORS origins carefully