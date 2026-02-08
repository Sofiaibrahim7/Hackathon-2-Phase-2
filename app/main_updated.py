from fastapi import FastAPI
from .api import auth, todos
from .database.db_selector import get_database_type, DatabaseType
from .database.neo4j import neo4j_conn
from .database.sqlite_fallback import SQLiteUserManager, SQLiteTodoManager

app = FastAPI(title="Todo Application API", version="1.0.0")

# Include authentication routes
app.include_router(auth.router)

# Include todos routes
app.include_router(todos.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Todo Application API"}

@app.on_event("startup")
def startup_event():
    db_type = get_database_type()
    if db_type == DatabaseType.NEO4J:
        try:
            neo4j_conn.connect()
        except Exception as e:
            print(f"Failed to connect to Neo4j: {e}")
            print("Falling back to SQLite...")
    else:
        # Initialize SQLite database
        SQLiteUserManager().init_db()

@app.on_event("shutdown")
def shutdown_event():
    db_type = get_database_type()
    if db_type == DatabaseType.NEO4J:
        neo4j_conn.close()

# Import models to ensure they are registered with SQLAlchemy after app is created
from . import models  # noqa: F401