# Phase-2 Data Models Specification

## Overview
This document defines the data models for the Todo Application Phase-2, focusing on user authentication and todo management with strict user isolation.

## Functional Requirements

### User Data Model
- Store user credentials securely with hashed passwords
- Maintain user identification with unique username and email
- Track user account status and creation/modification timestamps

### Todo Data Model  
- Store todo items with title, description, and completion status
- Associate each todo with a specific user owner
- Track creation and modification timestamps for todos
- Enforce user ownership to prevent cross-user data access

### Authentication Token Data Model
- Generate and store secure JWT tokens for user sessions
- Track token expiration and validity periods
- Associate tokens with specific user accounts

## Non-Functional Requirements

### Security Requirements
- Passwords must be stored using bcrypt hashing algorithm
- User isolation must be enforced at the database level
- Sensitive data should not be exposed in logs or responses
- All authentication tokens must have configurable expiration times

### Performance Requirements
- Database queries must execute within 100ms for typical operations
- Indexes must be created on frequently queried fields
- Foreign key relationships must be properly indexed for efficient joins

### Reliability Requirements
- Database transactions must maintain ACID properties
- Data integrity constraints must be enforced at the database level
- Backup and recovery procedures must be defined for data persistence

## Data Models

### User Model
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID/String | Primary Key, Not Null | Unique identifier for the user |
| username | String(50) | Unique, Not Null | Unique username for identification |
| email | String(100) | Unique, Not Null | User's email address |
| password_hash | String(255) | Not Null | Hashed password using bcrypt |
| created_at | DateTime | Not Null | Timestamp of account creation |
| updated_at | DateTime | Not Null | Timestamp of last account update |
| is_active | Boolean | Not Null, Default: true | Account active status |

### Todo Model
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID/String | Primary Key, Not Null | Unique identifier for the todo |
| title | String(200) | Not Null | Title of the todo item |
| description | Text | Optional | Detailed description of the todo |
| is_completed | Boolean | Not Null, Default: false | Completion status of the todo |
| owner_id | UUID/String | Foreign Key, Not Null | Reference to the user who owns this todo |
| created_at | DateTime | Not Null | Timestamp of todo creation |
| updated_at | DateTime | Not Null | Timestamp of last todo update |

### Relationships
- One User to Many Todos (One-to-Many)
- Todos.owner_id references Users.id

### Indexes
- Users table: Primary index on id, unique indexes on username and email
- Todos table: Primary index on id, foreign key index on owner_id, index on is_completed, index on created_at, composite index on (owner_id, is_completed)

## Error Handling Rules

### Data Validation Errors
- Return HTTP 422 for validation errors with specific field details
- Validate minimum and maximum length constraints
- Validate email format for email fields
- Validate required fields are not null

### Access Control Errors
- Return HTTP 403 for unauthorized access attempts
- Validate user ownership before allowing operations on todos
- Prevent users from accessing other users' data

### Database Errors
- Return HTTP 500 for database connectivity issues
- Log database errors for debugging while returning generic error messages to clients
- Handle constraint violations appropriately

## Acceptance Criteria

### User Data Model
- [ ] User accounts can be created with unique username and email
- [ ] Passwords are securely hashed before storage
- [ ] User authentication succeeds with correct credentials
- [ ] User data is properly retrieved and updated

### Todo Data Model
- [ ] Todos can be created with required fields
- [ ] Todos are properly associated with the correct user owner
- [ ] Users can only access their own todos
- [ ] Todos can be updated and deleted by their owners
- [ ] Todo completion status can be toggled correctly

### Security Requirements
- [ ] Passwords are never stored in plain text
- [ ] User isolation is maintained at all levels
- [ ] Authentication tokens are properly validated
- [ ] Unauthorized access attempts are prevented