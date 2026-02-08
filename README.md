# Phase 2 Todo Application

A full-stack Todo application with token-based authentication and user-specific Todo management.

## Features

- **Token-based Authentication**: Secure login system with JWT tokens
- **User-specific Todo Management**: Each user can only access their own todos
- **CRUD Operations**: Create, Read, Update, and Delete todos
- **Status Filtering**: Filter todos by completion status (completed/pending)
- **Responsive UI**: Mobile-friendly interface built with Next.js and Tailwind CSS

## Tech Stack

- **Frontend**: Next.js 14, React, TypeScript, Tailwind CSS
- **Backend**: Express.js, TypeScript
- **Authentication**: JWT (JSON Web Tokens)
- **Database**: In-memory storage (mock implementation)
- **Styling**: Tailwind CSS

## API Endpoints

### Authentication Endpoints

- `POST /auth/login` - Authenticate user and return JWT token
- `GET /auth/validate` - Validate JWT token and return user context

### Todo Management Endpoints

- `POST /todos` - Create a new Todo for the authenticated user
- `GET /todos` - Retrieve all Todos for the authenticated user (with optional status filtering)
- `GET /todos/:id` - Retrieve a specific Todo by ID
- `PUT /todos/:id` - Update an existing Todo
- `DELETE /todos/:id` - Delete a specific Todo

## Setup Instructions

1. Clone the repository
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the backend server:
   ```bash
   npm run server:dev
   ```
4. In a new terminal, start the frontend:
   ```bash
   npm run dev
   ```

## Demo Credentials

The application comes with two pre-configured demo users:

- **User 1**: Username: `testuser`, Password: `password123`
- **User 2**: Username: `demo`, Password: `demo123`

## Project Structure

```
backend/
├── src/
│   ├── app.ts              # Express app configuration
│   ├── server.ts           # Server entry point
│   ├── controllers/        # Request handlers
│   │   ├── authController.ts
│   │   └── todoController.ts
│   ├── middleware/         # Authentication middleware
│   │   └── authMiddleware.ts
│   ├── models/             # Data models
│   │   ├── User.ts
│   │   └── Todo.ts
│   ├── routes/             # Route definitions
│   │   ├── authRoutes.ts
│   │   ├── todoRoutes.ts
│   │   └── healthRoutes.ts
│   └── services/           # Business logic
│       ├── todoService.ts
│       └── userService.ts

frontend/
├── app/
│   ├── login/page.tsx      # Login page
│   └── page.tsx            # Main dashboard
├── src/
│   ├── lib/
│   │   └── api/            # API service layer
│   │       ├── client.ts
│   │       ├── authService.ts
│   │       └── todoService.ts
│   └── types/              # TypeScript interfaces
│       ├── auth.ts
│       └── todo.ts
```

## Security Features

- JWT tokens for stateless authentication
- User isolation - each user can only access their own todos
- Input validation on all endpoints
- Password hashing using bcrypt
- Proper error handling without exposing sensitive information

## Testing

The application includes integration tests in `test_todos_api.py` that verify:
- Authentication flow
- Todo CRUD operations
- User isolation enforcement
- API error handling
