from main import app
import uvicorn

if __name__ == "__main__":
    print("Starting FastAPI server...")
    print("Note: Neo4j is optional and disabled by default.")
    print("If you want to enable Neo4j, set NEO4J_ENABLED=true in your environment.")
    uvicorn.run(app, host="0.0.0.0", port=5000, reload=True)