from app.database.init_db import create_tables
from app.main import app
import uvicorn


if __name__ == "__main__":
    # Create database tables
    create_tables()

    # Run the application
    uvicorn.run(app, host="0.0.0.0", port=8000)