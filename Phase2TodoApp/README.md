# Phase 2 Todo App

A complete, full-stack todo application with authentication built using Next.js (frontend) and FastAPI (backend).

## Features

- ✅ Modern UI with TailwindCSS
- ✅ Token-based authentication
- ✅ User registration and login
- ✅ Create, read, update, and delete todos
- ✅ Demo accounts for quick testing
- ✅ SQLite database backend
- ✅ Concurrent startup for frontend and backend

## Prerequisites

- Node.js (v16 or higher)
- Python (v3.8 or higher)
- pip (Python package manager)

## Installation

### 1. Clone or download the project

### 2. Install dependencies

```bash
npm run install-all
```

This command will:
- Install frontend dependencies (in the `frontend` directory)
- Install backend dependencies (in the `backend` directory)

### 3. Run the application

#### Development mode (with hot reloading):

```bash
npm run dev
```

This will start both the frontend (on http://localhost:3000) and backend (on http://localhost:5000) concurrently.

#### Production mode:

```bash
npm start
```

## Demo Credentials

You can use the following demo accounts to test the application:

- Username: `testuser`, Password: `password123`
- Username: `demo`, Password: `demo123`

## Project Structure

```
Phase2TodoApp/
├── backend/                 # FastAPI backend
│   ├── main.py             # Main application file
│   ├── requirements.txt    # Python dependencies
│   └── run_server.py       # Server startup script
├── frontend/               # Next.js frontend
│   ├── app/                # Application routes
│   │   ├── login/          # Login page
│   │   ├── register/       # Registration page
│   │   ├── globals.css     # Global styles
│   │   ├── layout.tsx      # Layout component
│   │   └── page.tsx        # Main dashboard page
│   ├── package.json        # Frontend dependencies
│   ├── tailwind.config.js  # Tailwind configuration
│   └── ...                 # Other Next.js files
├── package.json            # Root package.json with concurrent scripts
└── README.md               # This file
```

## API Endpoints

### Authentication
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login and get JWT token

### Todos
- `GET /todos/` - Get all todos for the authenticated user
- `POST /todos/` - Create a new todo
- `GET /todos/{id}` - Get a specific todo
- `PUT /todos/{id}` - Update a specific todo
- `DELETE /todos/{id}` - Delete a specific todo

## Technologies Used

### Frontend
- Next.js 14
- React 18
- TypeScript
- TailwindCSS
- Axios (for API calls)

### Backend
- FastAPI
- Uvicorn (ASGI server)
- SQLite (primary database)
- Neo4j (optional graph database)
- PyJWT (JSON Web Tokens)
- Passlib (password hashing)

## Troubleshooting

### Common Issues

1. **Port already in use**: Make sure ports 3000 and 5000 are available
2. **Dependency issues**: Run `npm run install-all` to reinstall all dependencies
3. **Database connection**: The app creates the SQLite database automatically on first run

### Environment Variables

The application uses the following environment variables (with defaults):
- `PORT` (Backend): Defaults to 5000
- `DATABASE_URL`: Defaults to `todo_app.db`
- `NEO4J_ENABLED`: Set to "true" to enable Neo4j (defaults to "false")
- `NEO4J_URI`: Neo4j connection URI (defaults to "bolt://localhost:7687")
- `NEO4J_USER`: Neo4j username (defaults to "neo4j")
- `NEO4J_PASSWORD`: Neo4j password (defaults to "password")

### Neo4j Configuration

Neo4j integration is optional and disabled by default. To enable it:
1. Install Neo4j locally or use a Neo4j cloud service
2. Set `NEO4J_ENABLED=true` in your environment
3. Configure the connection settings with `NEO4J_URI`, `NEO4J_USER`, and `NEO4J_PASSWORD`

If Neo4j is unavailable or disabled, the application will seamlessly fall back to SQLite only.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.