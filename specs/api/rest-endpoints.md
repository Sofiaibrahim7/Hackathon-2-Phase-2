# REST API Endpoints Specification

## Overview
This document defines all REST API endpoints for the application, including authentication and task management endpoints. All protected endpoints require JWT authentication.

## Base URL
```
https://api.yourapp.com/v1
```

## Authentication
All protected endpoints require a valid JWT token in the Authorization header:
```
Authorization: Bearer {jwt_token_here}
```

## API Versioning
API versioning is done through URL path: `/v1`, `/v2`, etc.

## Global Headers
- `Content-Type`: `application/json` for all POST/PUT/PATCH requests
- `Accept`: `application/json` for all responses
- `Authorization`: `Bearer {jwt_token}` for authenticated endpoints

## Global Error Response Format
```json
{
  "error": {
    "code": "string",
    "message": "string",
    "details": "object or array (optional)"
  }
}
```

## Authentication Endpoints

### POST /auth/register
**Description**: Register a new user account
**Authentication**: None required

**Request Body**:
```json
{
  "email": "string (required, valid email format)",
  "password": "string (required, min 8 chars, strong password)",
  "first_name": "string (optional, max 50)",
  "last_name": "string (optional, max 50)"
}
```

**Success Response (201)**:
```json
{
  "id": "uuid",
  "email": "string",
  "first_name": "string",
  "last_name": "string",
  "created_at": "timestamp"
}
```

**Error Response**:
- 400: Validation error
- 409: Email already exists

### POST /auth/login
**Description**: Authenticate user and return JWT token
**Authentication**: None required

**Request Body**:
```json
{
  "email": "string (required)",
  "password": "string (required)"
}
```

**Success Response (200)**:
```json
{
  "token": "jwt_token_string",
  "refresh_token": "refresh_token_string",
  "expires_in": "integer (seconds until expiry)",
  "user": {
    "id": "uuid",
    "email": "string",
    "first_name": "string",
    "last_name": "string"
  }
}
```

**Error Response**:
- 400: Invalid request format
- 401: Invalid credentials

### POST /auth/refresh
**Description**: Refresh JWT token using refresh token
**Authentication**: Requires valid refresh token

**Request Body**:
```json
{
  "refresh_token": "string (required)"
}
```

**Success Response (200)**:
```json
{
  "token": "new_jwt_token_string",
  "refresh_token": "new_refresh_token_string",
  "expires_in": "integer (seconds until expiry)"
}
```

**Error Response**:
- 401: Invalid or expired refresh token

### POST /auth/logout
**Description**: Logout user (invalidate refresh token)
**Authentication**: Requires valid JWT token

**Request Body**: Empty

**Success Response (204)**: No content

**Error Response**:
- 401: Invalid or expired token

## Task Management Endpoints

### POST /tasks
**Description**: Create a new task
**Authentication**: Required (JWT)
**Authorization**: User can only create tasks for themselves

**Request Body**:
```json
{
  "title": "string (required, max 255)",
  "description": "string (optional, max 1000)",
  "priority": "enum ['low', 'medium', 'high'] (default: 'medium')",
  "status": "enum ['todo', 'in-progress', 'done'] (default: 'todo')"
}
```

**Success Response (201)**:
```json
{
  "id": "uuid",
  "title": "string",
  "description": "string",
  "priority": "string",
  "status": "string",
  "user_id": "uuid (authenticated user)",
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```

**Error Response**:
- 400: Validation error
- 401: Unauthorized
- 422: Unprocessable entity

### GET /tasks
**Description**: Get all tasks for the authenticated user
**Authentication**: Required (JWT)
**Authorization**: Returns only tasks belonging to authenticated user

**Query Parameters**:
- `page`: integer (default: 1)
- `limit`: integer (default: 10, max: 100)
- `status`: enum ['todo', 'in-progress', 'done'] (optional)
- `priority`: enum ['low', 'medium', 'high'] (optional)

**Success Response (200)**:
```json
{
  "data": [
    {
      "id": "uuid",
      "title": "string",
      "description": "string",
      "priority": "string",
      "status": "string",
      "user_id": "uuid",
      "created_at": "timestamp",
      "updated_at": "timestamp"
    }
  ],
  "pagination": {
    "page": "integer",
    "limit": "integer",
    "total": "integer",
    "pages": "integer"
  }
}
```

**Error Response**:
- 401: Unauthorized

### GET /tasks/{id}
**Description**: Get a specific task by ID
**Authentication**: Required (JWT)
**Authorization**: User can only access their own tasks

**Success Response (200)**:
```json
{
  "id": "uuid",
  "title": "string",
  "description": "string",
  "priority": "string",
  "status": "string",
  "user_id": "uuid",
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```

**Error Response**:
- 401: Unauthorized
- 403: Forbidden (trying to access someone else's task)
- 404: Not found

### PUT /tasks/{id}
**Description**: Update a specific task by ID
**Authentication**: Required (JWT)
**Authorization**: User can only update their own tasks

**Request Body**:
```json
{
  "title": "string (optional, max 255)",
  "description": "string (optional, max 1000)",
  "priority": "enum ['low', 'medium', 'high'] (optional)",
  "status": "enum ['todo', 'in-progress', 'done'] (optional)"
}
```

**Success Response (200)**:
```json
{
  "id": "uuid",
  "title": "string",
  "description": "string",
  "priority": "string",
  "status": "string",
  "user_id": "uuid",
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```

**Error Response**:
- 400: Validation error
- 401: Unauthorized
- 403: Forbidden (trying to update someone else's task)
- 404: Not found

### DELETE /tasks/{id}
**Description**: Delete a specific task by ID
**Authentication**: Required (JWT)
**Authorization**: User can only delete their own tasks

**Success Response (204)**: No content

**Error Response**:
- 401: Unauthorized
- 403: Forbidden (trying to delete someone else's task)
- 404: Not found

## Common Error Codes
- 400: Bad Request - Validation error or malformed request
- 401: Unauthorized - Missing or invalid authentication token
- 403: Forbidden - Insufficient permissions
- 404: Not Found - Requested resource does not exist
- 409: Conflict - Resource already exists (e.g., duplicate email)
- 422: Unprocessable Entity - Request valid but cannot be processed
- 429: Too Many Requests - Rate limit exceeded
- 500: Internal Server Error - Unexpected server error

## Rate Limiting
All endpoints are subject to rate limiting:
- Auth endpoints: 10 requests per minute per IP
- Task endpoints: 100 requests per minute per user
- Other endpoints: 1000 requests per minute per user

## Request Size Limits
- Request body: 10MB maximum
- Query parameters: 4KB maximum
- Headers: 8KB maximum

## Pagination
Most collection endpoints support pagination:
- Default page size: 10 items
- Maximum page size: 100 items
- Page numbering: 1-based
- Total count is included in response metadata