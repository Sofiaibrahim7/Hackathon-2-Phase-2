# API Service Layer

This API service layer handles all communication with the backend API and manages authentication tokens automatically.

## Features

- Automatic inclusion of JWT tokens in all requests
- Token storage in localStorage
- Interceptors for request/response handling
- Type-safe API calls using TypeScript interfaces
- Error handling and redirection on token expiration

## Services

### ApiClient
The base API client that handles:
- Base URL configuration
- Request/response interceptors
- Token management
- HTTP methods (GET, POST, PUT, DELETE, PATCH)

### AuthService
Handles authentication-related API calls:
- `login(credentials)`: Authenticates user and stores token
- `validateToken()`: Validates existing token
- `logout()`: Removes stored token

### TodoService
Handles todo-related API calls:
- `create(todoData)`: Creates a new todo
- `getAll(status?)`: Gets all todos for authenticated user
- `getById(id)`: Gets a specific todo
- `update(id, todoData)`: Updates an existing todo
- `delete(id)`: Deletes a todo

## Usage

```typescript
import { authService, todoService } from '@/lib/api';

// Login
await authService.login({ username: 'user', password: 'pass' });

// Create todo
const newTodo = await todoService.create({
  title: 'New Todo',
  description: 'Todo description'
});

// Get all todos
const todos = await todoService.getAll();
```

## Token Management

The API client automatically:
1. Includes the JWT token in the Authorization header for all requests
2. Stores the token in localStorage after login
3. Removes the token on logout
4. Redirects to login page if a 401 (Unauthorized) response is received