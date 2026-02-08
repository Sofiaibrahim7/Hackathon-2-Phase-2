# Phase-2 API Specification

## Overview
This document defines the API contracts for the Todo Application Phase-2, including authentication endpoints and todo management endpoints with token-based security.

## Functional Requirements

### Authentication API
- Provide login endpoint for user authentication
- Generate secure JWT tokens upon successful authentication
- Validate tokens for protected endpoints
- Handle authentication failures gracefully

### Todo Management API
- Allow authenticated users to create new todos
- Enable users to retrieve their own todos with optional filtering
- Permit users to view individual todos they own
- Allow users to update their own todos
- Enable users to delete their own todos
- Enforce user isolation to prevent unauthorized access

## Non-Functional Requirements

### Security Requirements
- All protected endpoints must require valid JWT tokens
- Authentication tokens must be validated for each request
- Sensitive information must not be exposed in API responses
- Rate limiting should be implemented to prevent abuse

### Performance Requirements
- API endpoints should respond within 500ms under normal load
- Authentication endpoints should respond within 200ms
- Bulk operations should be optimized for efficiency

### Reliability Requirements
- API must maintain 99% uptime during business hours
- Proper error handling must be implemented for all edge cases
- API responses must follow consistent format and status codes

## API Contracts

### Authentication Endpoints

#### POST /auth/login
Authenticate user and return JWT token

**Request:**
```json
{
  "username": "string (required)",
  "password": "string (required)"
}
```

**Responses:**
- 200: Successful authentication
```json
{
  "access_token": "jwt_token_string",
  "token_type": "bearer"
}
```
- 401: Invalid credentials
```json
{
  "detail": "Incorrect username or password"
}
```
- 422: Validation error
```json
{
  "detail": "Username and password are required"
}
```

#### GET /auth/validate
Validate JWT token and return user context

**Headers:**
```
Authorization: Bearer <token>
```

**Responses:**
- 200: Valid token
```json
{
  "user_id": "uuid_string",
  "username": "string"
}
```
- 401: Invalid or expired token
```json
{
  "detail": "Invalid or expired token"
}
```

### Todo Management Endpoints

#### POST /todos
Create a new todo for the authenticated user

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "title": "string (required, max 200 chars)",
  "description": "string (optional)"
}
```

**Responses:**
- 201: Todo created successfully
```json
{
  "id": "uuid_string",
  "title": "string",
  "description": "string",
  "is_completed": false,
  "owner_id": "uuid_string",
  "created_at": "datetime_iso_string",
  "updated_at": "datetime_iso_string"
}
```
- 401: Unauthorized
```json
{
  "detail": "Authentication required"
}
```
- 422: Validation error
```json
{
  "detail": "Title is required and must be less than 200 characters"
}
```

#### GET /todos
Retrieve all todos for the authenticated user

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- status: Filter by completion status ("completed", "pending") - optional

**Responses:**
- 200: Todos retrieved successfully
```json
{
  "todos": [
    {
      "id": "uuid_string",
      "title": "string",
      "description": "string",
      "is_completed": boolean,
      "created_at": "datetime_iso_string",
      "updated_at": "datetime_iso_string"
    }
  ]
}
```
- 401: Unauthorized
```json
{
  "detail": "Authentication required"
}
```

#### GET /todos/{todo_id}
Retrieve a specific todo by ID

**Headers:**
```
Authorization: Bearer <token>
```

**Path Parameters:**
- todo_id: UUID of the todo to retrieve

**Responses:**
- 200: Todo retrieved successfully
```json
{
  "id": "uuid_string",
  "title": "string",
  "description": "string",
  "is_completed": boolean,
  "created_at": "datetime_iso_string",
  "updated_at": "datetime_iso_string"
}
```
- 401: Unauthorized
```json
{
  "detail": "Authentication required"
}
```
- 403: Forbidden (trying to access another user's todo)
```json
{
  "detail": "Access denied"
}
```
- 404: Todo not found
```json
{
  "detail": "Todo not found"
}
```

#### PUT /todos/{todo_id}
Update an existing todo

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Path Parameters:**
- todo_id: UUID of the todo to update

**Request Body:**
```json
{
  "title": "string (optional)",
  "description": "string (optional)",
  "is_completed": boolean (optional)
}
```

**Responses:**
- 200: Todo updated successfully
```json
{
  "id": "uuid_string",
  "title": "string",
  "description": "string",
  "is_completed": boolean,
  "created_at": "datetime_iso_string",
  "updated_at": "datetime_iso_string"
}
```
- 401: Unauthorized
```json
{
  "detail": "Authentication required"
}
```
- 403: Forbidden (trying to update another user's todo)
```json
{
  "detail": "Access denied"
}
```
- 404: Todo not found
```json
{
  "detail": "Todo not found"
}
```
- 422: Validation error
```json
{
  "detail": "Title must be less than 200 characters"
}
```

#### DELETE /todos/{todo_id}
Delete a specific todo by ID

**Headers:**
```
Authorization: Bearer <token>
```

**Path Parameters:**
- todo_id: UUID of the todo to delete

**Responses:**
- 200: Todo deleted successfully
```json
{
  "message": "Todo deleted successfully"
}
```
- 401: Unauthorized
```json
{
  "detail": "Authentication required"
}
```
- 403: Forbidden (trying to delete another user's todo)
```json
{
  "detail": "Access denied"
}
```
- 404: Todo not found
```json
{
  "detail": "Todo not found"
}
```

## Error Handling Rules

### Authentication Errors
- Return HTTP 401 for invalid or expired tokens
- Include descriptive error message in response body
- Do not expose internal system details in error messages

### Authorization Errors
- Return HTTP 403 for unauthorized access attempts
- Validate that users can only access their own data
- Prevent cross-user data access

### Validation Errors
- Return HTTP 422 for request validation failures
- Include specific field validation errors when possible
- Validate all input parameters and request bodies

### Resource Errors
- Return HTTP 404 for non-existent resources
- Return appropriate error messages for missing resources
- Distinguish between unauthorized access and non-existent resources

### Server Errors
- Return HTTP 500 for internal server errors
- Log server errors for debugging purposes
- Return generic error messages to clients

## Acceptance Criteria

### Authentication API
- [ ] Login endpoint accepts valid credentials and returns JWT token
- [ ] Login endpoint rejects invalid credentials with appropriate error
- [ ] Token validation endpoint accepts valid tokens and returns user info
- [ ] Token validation endpoint rejects invalid/expired tokens

### Todo Management API
- [ ] Users can create todos with valid data
- [ ] Users can retrieve their own todos
- [ ] Users can retrieve individual todos they own
- [ ] Users can update their own todos
- [ ] Users can delete their own todos
- [ ] Users cannot access other users' todos
- [ ] All endpoints properly validate authentication tokens
- [ ] Error responses follow consistent format
- [ ] Validation errors are properly handled and communicated