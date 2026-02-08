from fastapi import FastAPI
from .api import auth, todos  # Make sure todos is imported

app = FastAPI(title="Todo Application API", version="1.0.0")

# Include authentication routes
app.include_router(auth.router)

# Include todos routes
app.include_router(todos.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Todo Application API"}

# This ensures all models are registered with SQLAlchemy
from . import models  # Add this import to ensure models are loaded