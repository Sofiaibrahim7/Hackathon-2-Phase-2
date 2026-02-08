from fastapi import FastAPI
from .api import auth, todos
from contextlib import asynccontextmanager
import os

# Set default to SQLite for Phase 2
db_type = os.getenv("DB_TYPE", "sqlite").lower()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database tables on startup
    from .database.init_db import create_tables
    create_tables()
    yield
    # No cleanup needed for SQLite

app = FastAPI(title="Todo Application API", version="1.0.0", lifespan=lifespan)

# Include authentication routes
app.include_router(auth.router)

# Include todos routes
app.include_router(todos.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Todo Application API"}

# Import models to ensure they are registered with SQLAlchemy after app is created
from . import models  # noqa: F401