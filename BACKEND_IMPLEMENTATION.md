# Phase 2 Todo Application - Backend Implementation

## Overview

This is the backend implementation of the Phase 2 Todo Application with token-based authentication and user-specific Todo management. The backend is built using FastAPI and follows the API contracts specified in the Phase 2 specification.

## Features Implemented

### Authentication Endpoints
- `POST /auth/login` - Authenticate user and return JWT token
- `GET /auth/validate` - Validate JWT token and return user context

### Todo Management Endpoints
- `POST /todos` - Create a new Todo for the authenticated user
- `GET /todos` - Retrieve all Todos for the authenticated user (with optional status filtering)
- `GET /todos/{todo_id}` - Retrieve a specific Todo by ID
- `PUT /todos/{todo_id}` - Update an existing Todo
- `DELETE /todos/{todo_id}` - Delete a specific Todo

## Security & User Ownership Validation

All Todo operations enforce user isolation by:
1. Validating JWT tokens on all protected endpoints
2. Verifying that the authenticated user owns the requested Todo
3. Returning 403 Forbidden for unauthorized access attempts
4. Automatically filtering queries by the authenticated user's ID

## Database Models

### Users Table
- `id` (UUID) - Primary key
- `username` (String) - Unique username
- `email` (String) - Unique email
- `password_hash` (String) - Hashed password
- `created_at`, `updated_at`, `is_active` - Metadata fields

### Todos Table
- `id` (UUID) - Primary key
- `title` (String, max 200 chars) - Required title
- `description` (Text) - Optional description
- `is_completed` (Boolean) - Completion status
- `owner_id` (UUID) - Foreign key to users table
- `created_at`, `updated_at` - Timestamps

## API Request/Response Examples

### Create Todo
```http
POST /todos
Authorization: Bearer <jwt_token>
Content-Type: application/json

{
  "title": "Complete project proposal",
  "description": "Finish writing the Q4 project proposal document"
}
```

Response:
```json
{
  "id": "f0e9d8c7-b6a5-4321-fedc-ba9876543210",
  "title": "Complete project proposal",
  "description": "Finish writing the Q4 project proposal document",
  "is_completed": false,
  "owner_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
  "created_at": "2023-10-15T11:00:00Z",
  "updated_at": "2023-10-15T11:00:00Z"
}
```

### Get Todos with Status Filter
```http
GET /todos?status=pending
Authorization: Bearer <jwt_token>
```

Response:
```json
{
  "todos": [
    {
      "id": "f0e9d8c7-b6a5-4321-fedc-ba9876543210",
      "title": "Complete project proposal",
      "description": "Finish writing the Q4 project proposal document",
      "is_completed": false,
      "created_at": "2023-10-15T11:00:00Z",
      "updated_at": "2023-10-15T11:00:00Z"
    }
  ]
}
```

## Error Handling

- `401 Unauthorized` - Invalid or missing authentication token
- `403 Forbidden` - User does not have permission to access the resource
- `404 Not Found` - Requested resource does not exist
- `422 Unprocessable Entity` - Validation errors in request data
- `500 Internal Server Error` - Unexpected server errors

## Running the Application

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python run_server.py
```

Or using uvicorn directly:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Testing

The API endpoints can be tested via the automatically generated Swagger UI at `http://localhost:8000/docs`.

## File Structure

```
app/
├── main.py                 # Main FastAPI application
├── api/
│   ├── auth.py             # Authentication endpoints
│   └── todos.py            # Todo management endpoints
├── models/
│   ├── user.py             # User model
│   ├── refresh_token.py    # Refresh token model
│   └── todo.py             # Todo model
├── database/
│   ├── __init__.py         # Database session setup
│   ├── config.py           # Database configuration
│   └── init_db.py          # Database initialization
```