"""
SQLite fallback implementation for when Neo4j is unavailable
This provides similar functionality to the Neo4j implementation
"""
import sqlite3
import uuid
import hashlib
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import contextmanager


class SQLiteUserManager:
    def __init__(self, db_path: str = "todo_app.db"):
        self.db_path = db_path
        self.init_db()

    def init_db(self):
        """Initialize the SQLite database with required tables"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    is_active BOOLEAN NOT NULL DEFAULT 1
                )
            """)
            
            # Create todos table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS todos (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT,
                    is_completed BOOLEAN NOT NULL DEFAULT 0,
                    owner_id TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (owner_id) REFERENCES users (id)
                )
            """)
            
            conn.commit()

    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        try:
            yield conn
        finally:
            conn.close()

    def hash_password(self, password: str) -> str:
        """Hash a password using SHA256 (for demo purposes, bcrypt would be better in production)"""
        return hashlib.sha256(password.encode()).hexdigest()

    def create_user(self, username: str, email: str, password: str) -> Dict[str, Any]:
        """Create a new user with hashed password"""
        user_id = str(uuid.uuid4())
        password_hash = self.hash_password(password)
        now = datetime.utcnow().isoformat()

        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    INSERT INTO users (id, username, email, password_hash, created_at, updated_at, is_active)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (user_id, username, email, password_hash, now, now, True))
                
                conn.commit()
                
                return {
                    "id": user_id,
                    "username": username,
                    "email": email,
                    "created_at": now,
                    "is_active": True
                }
            except sqlite3.IntegrityError as e:
                if "username" in str(e):
                    raise ValueError("Username already taken")
                elif "email" in str(e):
                    raise ValueError("Email already taken")
                else:
                    raise e

    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            row = cursor.fetchone()
            
            if row:
                return {
                    "id": row["id"],
                    "username": row["username"],
                    "email": row["email"],
                    "password_hash": row["password_hash"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"],
                    "is_active": bool(row["is_active"])
                }
            return None

    def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            
            if row:
                return {
                    "id": row["id"],
                    "username": row["username"],
                    "email": row["email"],
                    "password_hash": row["password_hash"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"],
                    "is_active": bool(row["is_active"])
                }
            return None

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against a hash"""
        return self.hash_password(plain_password) == hashed_password


class SQLiteTodoManager:
    def __init__(self, db_path: str = "todo_app.db"):
        self.db_path = db_path

    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        try:
            yield conn
        finally:
            conn.close()

    def create_todo(self, title: str, description: Optional[str], owner_id: str) -> Dict[str, Any]:
        """Create a new todo for a user"""
        todo_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO todos (id, title, description, is_completed, owner_id, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (todo_id, title, description, False, owner_id, now, now))
            
            conn.commit()
            
            return {
                "id": todo_id,
                "title": title,
                "description": description,
                "is_completed": False,
                "owner_id": owner_id,
                "created_at": now,
                "updated_at": now
            }

    def get_todos_by_owner(self, owner_id: str, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all todos for a specific user, optionally filtered by status"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            query = "SELECT * FROM todos WHERE owner_id = ?"
            params = [owner_id]
            
            if status:
                if status.lower() == "completed":
                    query += " AND is_completed = 1"
                elif status.lower() == "pending":
                    query += " AND is_completed = 0"
            
            query += " ORDER BY created_at DESC"
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            todos = []
            for row in rows:
                todos.append({
                    "id": row["id"],
                    "title": row["title"],
                    "description": row["description"],
                    "is_completed": bool(row["is_completed"]),
                    "owner_id": row["owner_id"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                })
            
            return todos

    def get_todo_by_id_and_owner(self, todo_id: str, owner_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific todo by ID and owner ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM todos WHERE id = ? AND owner_id = ?",
                (todo_id, owner_id)
            )
            row = cursor.fetchone()
            
            if row:
                return {
                    "id": row["id"],
                    "title": row["title"],
                    "description": row["description"],
                    "is_completed": bool(row["is_completed"]),
                    "owner_id": row["owner_id"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
            return None

    def update_todo(self, todo_id: str, owner_id: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Update a todo by ID for a specific owner"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Build the SET clause dynamically
            set_parts = []
            params = []
            
            for key, value in kwargs.items():
                if key in ["title", "description", "is_completed"]:
                    set_parts.append(f"{key} = ?")
                    params.append(value)
            
            if not set_parts:
                return None
            
            set_clause = ", ".join(set_parts)
            params.extend([datetime.utcnow().isoformat(), todo_id, owner_id])
            
            query = f"""
                UPDATE todos 
                SET {set_clause}, updated_at = ?
                WHERE id = ? AND owner_id = ?
            """
            
            cursor.execute(query, params)
            
            if cursor.rowcount > 0:
                # Get the updated todo
                cursor.execute(
                    "SELECT * FROM todos WHERE id = ? AND owner_id = ?",
                    (todo_id, owner_id)
                )
                row = cursor.fetchone()
                
                if row:
                    return {
                        "id": row["id"],
                        "title": row["title"],
                        "description": row["description"],
                        "is_completed": bool(row["is_completed"]),
                        "owner_id": row["owner_id"],
                        "created_at": row["created_at"],
                        "updated_at": row["updated_at"]
                    }
            
            return None

    def delete_todo(self, todo_id: str, owner_id: str) -> bool:
        """Delete a todo by ID for a specific owner"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM todos WHERE id = ? AND owner_id = ?",
                (todo_id, owner_id)
            )
            
            conn.commit()
            return cursor.rowcount > 0


# Example usage:
if __name__ == "__main__":
    # Initialize the database managers
    user_manager = SQLiteUserManager()
    todo_manager = SQLiteTodoManager()
    
    # Example: Create a user
    user = user_manager.create_user("testuser", "test@example.com", "password123")
    print(f"Created user: {user}")
    
    # Example: Create a todo for the user
    todo = todo_manager.create_todo("Test Todo", "This is a test todo", user["id"])
    print(f"Created todo: {todo}")
    
    # Example: Get todos for the user
    todos = todo_manager.get_todos_by_owner(user["id"])
    print(f"User's todos: {todos}")