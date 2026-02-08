# Task CRUD Operations Specification

## Overview
This specification defines the Create, Read, Update, and Delete operations for tasks in the application. All task operations are secured with JWT authentication and filtered by the authenticated user's ID.

## Requirements
- All task operations require valid JWT authentication
- Tasks must be filtered by the authenticated user's ID
- Support full CRUD operations: Create, Read (single/list), Update, Delete
- Include proper error handling and validation

## User Stories

### US1: Create Task (P1 - MVP)
**As an** authenticated user
**I want to** create new tasks
**So that** I can track my work and responsibilities

**Acceptance Criteria:**
- [ ] User can create a task with title, description, and priority
- [ ] Created task is associated with the authenticated user's ID
- [ ] System validates required fields before creation
- [ ] User receives appropriate success/error response

### US2: Read Tasks (P1 - MVP)
**As an** authenticated user
**I want to** view my tasks
**So that** I can manage my work

**Acceptance Criteria:**
- [ ] User can list all their tasks (filtered by user_id)
- [ ] User can view individual task details
- [ ] Tasks are properly paginated if there are many
- [ ] Unauthorized users cannot access others' tasks

### US3: Update Task (P2)
**As an** authenticated user
**I want to** modify my tasks
**So that** I can keep them up to date

**Acceptance Criteria:**
- [ ] User can update task title, description, priority, status
- [ ] Only the task owner can update their tasks
- [ ] System validates updated data before saving
- [ ] User receives appropriate success/error response

### US4: Delete Task (P2)
**As an** authenticated user
**I want to** remove tasks I no longer need
**So that** my task list stays organized

**Acceptance Criteria:**
- [ ] User can delete their own tasks
- [ ] Only the task owner can delete their tasks
- [ ] User receives appropriate success/error response
- [ ] Deleted tasks are no longer accessible

## API Endpoints

### POST /api/tasks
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

**Error Responses**:
- 400: Validation error
- 401: Unauthorized
- 422: Unprocessable entity

### GET /api/tasks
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

**Error Responses**:
- 401: Unauthorized

### GET /api/tasks/{id}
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

**Error Responses**:
- 401: Unauthorized
- 403: Forbidden (trying to access someone else's task)
- 404: Not found

### PUT /api/tasks/{id}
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

**Error Responses**:
- 400: Validation error
- 401: Unauthorized
- 403: Forbidden (trying to update someone else's task)
- 404: Not found

### DELETE /api/tasks/{id}
**Description**: Delete a specific task by ID
**Authentication**: Required (JWT)
**Authorization**: User can only delete their own tasks

**Success Response (204)**: No content

**Error Responses**:
- 401: Unauthorized
- 403: Forbidden (trying to delete someone else's task)
- 404: Not found

## Business Rules
- Users can only access, modify, or delete their own tasks
- Task titles must be between 1 and 255 characters
- Task descriptions must be 1000 characters or less
- Tasks are automatically assigned the authenticated user's ID upon creation
- All tasks have creation and update timestamps

## Validation Rules
- Title: Required, 1-255 characters
- Description: Optional, 0-1000 characters
- Priority: Optional, default "medium", allowed values: low, medium, high
- Status: Optional, default "todo", allowed values: todo, in-progress, done
- User ID: Automatically set from JWT token, cannot be overridden by client

## Error Handling
- Invalid input: Return 400 with validation errors
- Unauthorized access: Return 401
- Forbidden access: Return 403
- Resource not found: Return 404
- Server errors: Return 500 with generic message

## Security Considerations
- All endpoints require JWT authentication
- User ID filtering prevents unauthorized access to other users' tasks
- Input validation prevents injection attacks
- Rate limiting should be implemented at the API gateway level