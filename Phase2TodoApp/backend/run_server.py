import uvicorn
import os

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"Starting server on port {port}...")
    print("Neo4j is optional. Set NEO4J_ENABLED=true to enable Neo4j integration.")
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)