# Database Schema Specification

## Overview
This document defines the database schema for the application, including tables for users and tasks. The schema supports JWT-based authentication and user-specific task filtering.

## Database Technology
- **Type**: PostgreSQL (recommended) or compatible SQL database
- **Version**: PostgreSQL 12+ or equivalent
- **Connection**: Environment-based configuration

## Tables

### users table
Stores user account information.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY, NOT NULL, DEFAULT gen_random_uuid() | Unique user identifier |
| email | VARCHAR(255) | UNIQUE, NOT NULL | User's email address |
| password_hash | VARCHAR(255) | NOT NULL | Hashed password using bcrypt/Argon2 |
| first_name | VARCHAR(50) | NULL | User's first name |
| last_name | VARCHAR(50) | NULL | User's last name |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Account creation timestamp |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Last update timestamp |

**Indexes:**
- `users_email_idx`: UNIQUE INDEX ON (email) - for fast email lookups
- `users_created_at_idx`: INDEX ON (created_at) - for chronological queries

**Triggers:**
- `update_updated_at_trigger`: Automatically updates `updated_at` on row changes

### tasks table
Stores task information linked to users.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY, NOT NULL, DEFAULT gen_random_uuid() | Unique task identifier |
| title | VARCHAR(255) | NOT NULL | Task title |
| description | TEXT | NULL | Task description (max 1000 chars) |
| priority | VARCHAR(20) | NOT NULL, DEFAULT 'medium', CHECK (priority IN ('low', 'medium', 'high')) | Task priority level |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'todo', CHECK (status IN ('todo', 'in-progress', 'done')) | Current task status |
| user_id | UUID | NOT NULL, FOREIGN KEY (references users.id) | Owner of the task |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Task creation timestamp |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Last update timestamp |

**Indexes:**
- `tasks_user_id_idx`: INDEX ON (user_id) - for filtering by user
- `tasks_status_idx`: INDEX ON (status) - for filtering by status
- `tasks_priority_idx`: INDEX ON (priority) - for filtering by priority
- `tasks_created_at_idx`: INDEX ON (created_at) - for chronological queries
- `tasks_user_status_idx`: COMPOSITE INDEX ON (user_id, status) - for user + status filtering

**Foreign Keys:**
- `fk_tasks_user_id`: REFERENCES users(id) ON DELETE CASCADE - ensures referential integrity

**Triggers:**
- `update_updated_at_trigger`: Automatically updates `updated_at` on row changes

### refresh_tokens table (Optional)
Stores refresh tokens for session management.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY, NOT NULL, DEFAULT gen_random_uuid() | Unique token identifier |
| token | VARCHAR(255) | NOT NULL, UNIQUE | Hashed refresh token |
| user_id | UUID | NOT NULL, FOREIGN KEY (references users.id) | Associated user |
| expires_at | TIMESTAMP | NOT NULL | Token expiration timestamp |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Token creation timestamp |
| revoked | BOOLEAN | NOT NULL, DEFAULT FALSE | Whether token has been revoked |

**Indexes:**
- `refresh_tokens_token_idx`: UNIQUE INDEX ON (token) - for fast token lookups
- `refresh_tokens_user_id_idx`: INDEX ON (user_id) - for user-based queries
- `refresh_tokens_expires_at_idx`: INDEX ON (expires_at) - for cleanup queries

**Foreign Keys:**
- `fk_refresh_tokens_user_id`: REFERENCES users(id) ON DELETE CASCADE

## Relationships
- One user (users) can have many tasks (tasks) - One-to-Many relationship
- One user (users) can have many refresh tokens (refresh_tokens) - One-to-Many relationship
- Tasks are automatically deleted when the owning user is deleted (CASCADE)

## Constraints
- All tables have `created_at` and `updated_at` timestamps
- Tasks must belong to a valid user (foreign key constraint)
- Priority and status fields have restricted values (CHECK constraints)
- Email addresses must be unique (UNIQUE constraint)
- Password hashes are stored, not plain text passwords

## Indexes Justification
- `users_email_idx`: Critical for authentication performance (login by email)
- `tasks_user_id_idx`: Essential for filtering tasks by authenticated user
- `tasks_status_idx` and `tasks_priority_idx`: For filtering tasks in UI
- `tasks_user_status_idx`: Composite index for common user + status queries
- Timestamp indexes: For sorting and pagination

## Sample Queries

### Get user's tasks (filtered by user_id)
```sql
SELECT id, title, description, priority, status, created_at, updated_at
FROM tasks
WHERE user_id = $1
ORDER BY created_at DESC
LIMIT $2 OFFSET $3;
```

### Create a new task
```sql
INSERT INTO tasks (title, description, priority, status, user_id)
VALUES ($1, $2, $3, $4, $5)
RETURNING id, title, description, priority, status, user_id, created_at, updated_at;
```

### Update a task (ensure user owns the task)
```sql
UPDATE tasks
SET title = $1, description = $2, priority = $3, status = $4, updated_at = NOW()
WHERE id = $5 AND user_id = $6
RETURNING id, title, description, priority, status, user_id, created_at, updated_at;
```

### Delete a task (ensure user owns the task)
```sql
DELETE FROM tasks
WHERE id = $1 AND user_id = $2;
```

## Migration Scripts

### Initial Schema Migration
```sql
-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Create tasks table
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    priority VARCHAR(20) NOT NULL DEFAULT 'medium',
    status VARCHAR(20) NOT NULL DEFAULT 'todo',
    user_id UUID NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT fk_tasks_user_id FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT chk_task_priority CHECK (priority IN ('low', 'medium', 'high')),
    CONSTRAINT chk_task_status CHECK (status IN ('todo', 'in-progress', 'done'))
);

-- Create refresh_tokens table (optional)
CREATE TABLE refresh_tokens (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    token VARCHAR(255) UNIQUE NOT NULL,
    user_id UUID NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    revoked BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT fk_refresh_tokens_user_id FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Create indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_created_at ON users(created_at);

CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_priority ON tasks(priority);
CREATE INDEX idx_tasks_created_at ON tasks(created_at);
CREATE INDEX idx_tasks_user_status ON tasks(user_id, status);

CREATE INDEX idx_refresh_tokens_token ON refresh_tokens(token);
CREATE INDEX idx_refresh_tokens_user_id ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_expires_at ON refresh_tokens(expires_at);

-- Create trigger function for updating updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply triggers to tables
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_tasks_updated_at BEFORE UPDATE ON tasks FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_refresh_tokens_updated_at BEFORE UPDATE ON refresh_tokens FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

## Security Considerations
- Passwords must be hashed using bcrypt or Argon2 before storing
- Refresh tokens should be stored as hashes for security
- Connection strings should use environment variables
- Database connections should use SSL where possible
- Regular backups should be performed with encryption

## Performance Considerations
- Proper indexing on user_id for task filtering
- Efficient pagination using LIMIT/OFFSET or cursor-based pagination
- Consider partitioning for large datasets
- Connection pooling should be used in the application layer