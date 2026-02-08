import os

# Set environment variable to use SQLite instead of Neo4j BEFORE importing app
os.environ["DB_TYPE"] = "sqlite"

from app.main import app
import uvicorn


if __name__ == "__main__":
    # Run the application
    uvicorn.run(app, host="0.0.0.0", port=8000)