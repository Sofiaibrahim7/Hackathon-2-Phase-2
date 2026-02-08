from app.database.init_db import create_tables
from app.main_updated import app
import uvicorn
import os


if __name__ == "__main__":
    # Create database tables for SQLAlchemy (if needed)
    # For now, we'll skip this since we're using SQLite fallback
    # create_tables()
    
    # Set environment variable to use SQLite instead of Neo4j
    os.environ["DB_TYPE"] = "sqlite"

    # Run the application
    uvicorn.run(app, host="0.0.0.0", port=8000)