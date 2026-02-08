from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from datetime import datetime, timedelta
from typing import Optional, List
import sqlite3
import hashlib
import jwt
from passlib.context import CryptContext
import os

# Initialize FastAPI app
app = FastAPI(title="Todo API", version="1.0.0")

# Security settings
SECRET_KEY = "your-secret-key-change-this-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "todo_app.db")

def get_db_connection():
    conn = sqlite3.connect(DATABASE_URL)
    conn.row_factory = sqlite3.Row
    return conn

# Neo4j optional integration - LAZY INITIALIZATION
NEO4J_ENABLED = os.getenv("NEO4J_ENABLED", "false").lower() == "true"
neo4j_driver = None

def get_neo4j_driver():
    """Lazy initialization of Neo4j driver - only connects when first needed"""
    global neo4j_driver, NEO4J_ENABLED

    if not NEO4J_ENABLED:
        return None

    if neo4j_driver is not None:
        return neo4j_driver

    try:
        import neo4j
        from neo4j import GraphDatabase

        NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
        NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

        neo4j_driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

        # Test connection with timeout to avoid hanging
        with neo4j_driver.session() as session:
            session.run("RETURN 1")

        print("Neo4j connection established successfully!")
        return neo4j_driver
    except ImportError:
        print("Neo4j package not installed. Continuing with SQLite only.")
        NEO4J_ENABLED = False
        return None
    except Exception as e:
        print(f"Neo4j connection failed: {e}. Continuing with SQLite only.")
        NEO4J_ENABLED = False
        return None

if NEO4J_ENABLED:
    print("Neo4j is enabled but will be initialized lazily when first accessed.")
else:
    print("Neo4j is disabled. Using SQLite only.")

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed BOOLEAN DEFAULT 0,
            owner_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (owner_id) REFERENCES users (id)
        )
    ''')

    # Create demo users if they don't exist
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE username = ?", ("testuser",))
    if cursor.fetchone() is None:
        hashed_password = pwd_context.hash("password123")
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("testuser", hashed_password)
        )

    cursor.execute("SELECT id FROM users WHERE username = ?", ("demo",))
    if cursor.fetchone() is None:
        hashed_password = pwd_context.hash("demo123")
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("demo", hashed_password)
        )

    conn.commit()
    conn.close()

    # Initialize Neo4j if enabled
    if NEO4J_ENABLED:
        neo4j_conn = get_neo4j_driver()
        if neo4j_conn:
            try:
                with neo4j_conn.session() as session:
                    # Create indexes if they don't exist
                    session.run("CREATE INDEX user_username IF NOT EXISTS FOR (u:User) ON (u.username)")
                    session.run("CREATE INDEX todo_id IF NOT EXISTS FOR (t:Todo) ON (t.id)")

                    # Create demo users in Neo4j if they don't exist
                    session.run("""
                        MERGE (u:User {username: $username})
                        ON CREATE SET u.password_hash = $password_hash, u.created_at = $created_at
                        """,
                        username="testuser",
                        password_hash=pwd_context.hash("password123"),
                        created_at=datetime.utcnow().isoformat()
                    )

                    session.run("""
                        MERGE (u:User {username: $username})
                        ON CREATE SET u.password_hash = $password_hash, u.created_at = $created_at
                        """,
                        username="demo",
                        password_hash=pwd_context.hash("demo123"),
                        created_at=datetime.utcnow().isoformat()
                    )

                print("Neo4j initialization completed successfully!")
            except Exception as e:
                print(f"Neo4j initialization failed: {e}. Continuing with SQLite only.")
            # Don't disable globally here, just continue with SQLite

# Models
class User(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    created_at: str

class TodoBase(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False

class TodoCreate(TodoBase):
    pass

class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

class Todo(TodoBase):
    id: int
    owner_id: int
    created_at: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# Helper functions
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def authenticate_user(username: str, password: str):
    # Try Neo4j first if enabled, fall back to SQLite
    if NEO4J_ENABLED:
        neo4j_conn = get_neo4j_driver()
        if neo4j_conn:
            try:
                with neo4j_conn.session() as session:
                    result = session.run(
                        "MATCH (u:User {username: $username}) RETURN u.password_hash AS password_hash, u.id AS id",
                        username=username
                    )
                    record = result.single()

                    if record and verify_password(password, record["password_hash"]):
                        # Return user data from Neo4j
                        return {
                            "id": record["id"],
                            "username": username,
                            "password_hash": record["password_hash"]
                        }
            except Exception as e:
                print(f"Neo4j authentication failed: {e}, falling back to SQLite")

    # Fall back to SQLite authentication
    conn = get_db_connection()
    user_row = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()

    if user_row and verify_password(password, user_row["password_hash"]):
        return dict(user_row)
    return None

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except jwt.PyJWTError:
        raise credentials_exception

    # Try Neo4j first if enabled, fall back to SQLite
    if NEO4J_ENABLED:
        neo4j_conn = get_neo4j_driver()
        if neo4j_conn:
            try:
                with neo4j_conn.session() as session:
                    result = session.run(
                        "MATCH (u:User {username: $username}) RETURN u.id AS id, u.username AS username",
                        username=token_data.username
                    )
                    record = result.single()

                    if record:
                        return {
                            "id": record["id"],
                            "username": record["username"]
                        }
            except Exception as e:
                print(f"Neo4j user lookup failed: {e}, falling back to SQLite")

    # Fall back to SQLite
    conn = get_db_connection()
    user_row = conn.execute(
        "SELECT * FROM users WHERE username = ?", (token_data.username,)
    ).fetchone()
    conn.close()

    if user_row is None:
        raise credentials_exception
    return dict(user_row)

# Routes
@app.on_event("startup")
def startup_event():
    init_db()

@app.post("/auth/register", response_model=UserResponse)
def register(user: User):
    conn = get_db_connection()
    try:
        hashed_password = get_password_hash(user.password)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (user.username, hashed_password)
        )
        user_id = cursor.lastrowid
        conn.commit()
        
        # Return the created user
        user_row = conn.execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        conn.close()
        
        return dict(user_row)
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )

@app.post("/auth/login", response_model=Token)
def login(user: User):
    db_user = authenticate_user(user.username, user.password)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": db_user["username"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/todos/", response_model=List[Todo])
def get_todos(current_user: dict = Depends(get_current_user)):
    # Try Neo4j first if enabled, fall back to SQLite
    if NEO4J_ENABLED:
        neo4j_conn = get_neo4j_driver()
        if neo4j_conn:
            try:
                with neo4j_conn.session() as session:
                    result = session.run("""
                        MATCH (u:User)-[:OWNS]->(t:Todo)
                        WHERE u.id = $user_id
                        RETURN t.id AS id, t.title AS title, t.description AS description,
                               t.completed AS completed, t.owner_id AS owner_id, t.created_at AS created_at
                        ORDER BY t.created_at DESC
                    """, user_id=current_user["id"])

                    todos = []
                    for record in result:
                        todos.append({
                            "id": record["id"],
                            "title": record["title"],
                            "description": record["description"],
                            "completed": record["completed"],
                            "owner_id": record["owner_id"],
                            "created_at": record["created_at"]
                        })
                    return todos
            except Exception as e:
                print(f"Neo4j get_todos failed: {e}, falling back to SQLite")

    # Fall back to SQLite
    conn = get_db_connection()
    todos = conn.execute(
        "SELECT * FROM todos WHERE owner_id = ? ORDER BY created_at DESC",
        (current_user["id"],)
    ).fetchall()
    conn.close()

    return [dict(todo) for todo in todos]

@app.post("/todos/", response_model=Todo)
def create_todo(todo: TodoCreate, current_user: dict = Depends(get_current_user)):
    # Insert into both Neo4j and SQLite if Neo4j is enabled
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO todos (title, description, completed, owner_id)
           VALUES (?, ?, ?, ?)""",
        (todo.title, todo.description, todo.completed, current_user["id"])
    )
    todo_id = cursor.lastrowid
    conn.commit()

    created_todo = conn.execute(
        "SELECT * FROM todos WHERE id = ?", (todo_id,)
    ).fetchone()
    conn.close()

    # Also insert into Neo4j if enabled
    if NEO4J_ENABLED:
        neo4j_conn = get_neo4j_driver()
        if neo4j_conn:
            try:
                with neo4j_conn.session() as session:
                    session.run("""
                        MATCH (u:User)
                        WHERE u.id = $user_id
                        CREATE (t:Todo {
                            id: $todo_id,
                            title: $title,
                            description: $description,
                            completed: $completed,
                            owner_id: $owner_id,
                            created_at: $created_at
                        })
                        CREATE (u)-[:OWNS]->(t)
                    """,
                    user_id=current_user["id"],
                    todo_id=todo_id,
                    title=todo.title,
                    description=todo.description,
                    completed=todo.completed,
                    owner_id=current_user["id"],
                    created_at=datetime.utcnow().isoformat()
                    )
            except Exception as e:
                print(f"Neo4j create_todo failed: {e}")

    return dict(created_todo)

@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: int, current_user: dict = Depends(get_current_user)):
    # Try Neo4j first if enabled, fall back to SQLite
    if NEO4J_ENABLED:
        neo4j_conn = get_neo4j_driver()
        if neo4j_conn:
            try:
                with neo4j_conn.session() as session:
                    result = session.run("""
                        MATCH (u:User)-[:OWNS]->(t:Todo)
                        WHERE u.id = $user_id AND t.id = $todo_id
                        RETURN t.id AS id, t.title AS title, t.description AS description,
                               t.completed AS completed, t.owner_id AS owner_id, t.created_at AS created_at
                    """, user_id=current_user["id"], todo_id=todo_id)

                    record = result.single()
                    if record:
                        return {
                            "id": record["id"],
                            "title": record["title"],
                            "description": record["description"],
                            "completed": record["completed"],
                            "owner_id": record["owner_id"],
                            "created_at": record["created_at"]
                        }
            except Exception as e:
                print(f"Neo4j get_todo failed: {e}, falling back to SQLite")

    # Fall back to SQLite
    conn = get_db_connection()
    todo = conn.execute(
        "SELECT * FROM todos WHERE id = ? AND owner_id = ?",
        (todo_id, current_user["id"])
    ).fetchone()
    conn.close()

    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return dict(todo)

@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, todo_update: TodoUpdate, current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()

    # Check if todo exists and belongs to user
    existing_todo = conn.execute(
        "SELECT * FROM todos WHERE id = ? AND owner_id = ?",
        (todo_id, current_user["id"])
    ).fetchone()

    if existing_todo is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Todo not found")

    # Prepare update fields
    update_fields = []
    values = []

    if todo_update.title is not None:
        update_fields.append("title = ?")
        values.append(todo_update.title)

    if todo_update.description is not None:
        update_fields.append("description = ?")
        values.append(todo_update.description)

    if todo_update.completed is not None:
        update_fields.append("completed = ?")
        values.append(todo_update.completed)

    if not update_fields:
        conn.close()
        raise HTTPException(status_code=400, detail="No fields to update")

    values.append(todo_id)
    values.append(current_user["id"])

    query = f"UPDATE todos SET {', '.join(update_fields)} WHERE id = ? AND owner_id = ?"
    conn.execute(query, values)
    conn.commit()

    updated_todo = conn.execute(
        "SELECT * FROM todos WHERE id = ?", (todo_id,)
    ).fetchone()
    conn.close()

    # Also update in Neo4j if enabled
    if NEO4J_ENABLED:
        neo4j_conn = get_neo4j_driver()
        if neo4j_conn:
            try:
                with neo4j_conn.session() as session:
                    # Build the Cypher query dynamically based on what fields are being updated
                    set_clauses = []
                    params = {"todo_id": todo_id, "user_id": current_user["id"]}

                    if todo_update.title is not None:
                        set_clauses.append("t.title = $title")
                        params["title"] = todo_update.title

                    if todo_update.description is not None:
                        set_clauses.append("t.description = $description")
                        params["description"] = todo_update.description

                    if todo_update.completed is not None:
                        set_clauses.append("t.completed = $completed")
                        params["completed"] = todo_update.completed

                    if set_clauses:
                        query = f"""
                            MATCH (u:User)-[:OWNS]->(t:Todo)
                            WHERE u.id = $user_id AND t.id = $todo_id
                            SET {", ".join(set_clauses)}
                        """
                        session.run(query, **params)
            except Exception as e:
                print(f"Neo4j update_todo failed: {e}")

    return dict(updated_todo)

@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int, current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()

    # Check if todo exists and belongs to user
    existing_todo = conn.execute(
        "SELECT * FROM todos WHERE id = ? AND owner_id = ?",
        (todo_id, current_user["id"])
    ).fetchone()

    if existing_todo is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Todo not found")

    conn.execute("DELETE FROM todos WHERE id = ? AND owner_id = ?", (todo_id, current_user["id"]))
    conn.commit()

    # Also delete from Neo4j if enabled
    if NEO4J_ENABLED:
        neo4j_conn = get_neo4j_driver()
        if neo4j_conn:
            try:
                with neo4j_conn.session() as session:
                    session.run("""
                        MATCH (u:User)-[:OWNS]->(t:Todo)
                        WHERE u.id = $user_id AND t.id = $todo_id
                        DETACH DELETE t
                    """, user_id=current_user["id"], todo_id=todo_id)
            except Exception as e:
                print(f"Neo4j delete_todo failed: {e}")

    conn.close()

    return {"message": "Todo deleted successfully"}

@app.get("/")
def read_root():
    return {"message": "Todo API is running!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)