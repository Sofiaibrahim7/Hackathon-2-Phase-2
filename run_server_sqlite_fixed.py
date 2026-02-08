import os
from app.main import app
import uvicorn


if __name__ == "__main__":
    # Set environment variable to use SQLite instead of Neo4j
    os.environ["DB_TYPE"] = "sqlite"
    
    # Import after setting environment variable to ensure proper configuration
    from app.database.neo4j import neo4j_conn
    
    # Override the startup event to skip Neo4j connection when using SQLite
    import asyncio
    from contextlib import asynccontextmanager

    @asynccontextmanager
    async def lifespan(app):
        # Only connect to Neo4j if DB_TYPE is not sqlite
        db_type = os.getenv("DB_TYPE", "neo4j").lower()
        if db_type != "sqlite":
            neo4j_conn.connect()
        yield
        # Close connection on shutdown if using Neo4j
        if db_type != "sqlite":
            neo4j_conn.close()

    # Update the app with the new lifespan
    app.router.lifespan_context = lifespan

    # Run the application
    uvicorn.run(app, host="0.0.0.0", port=8000)