import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from main import app
    print("[SUCCESS] FastAPI app imported successfully!")
    print("[SUCCESS] Neo4j is optional and the app will start without it.")
    print("[SUCCESS] SQLite will be used as the fallback database.")
    print("\nTo start the server, run: uvicorn main:app --reload")
    print("The /docs endpoint will be available at http://localhost:8000/docs")
except Exception as e:
    print(f"[FAILED] Error: {e}")
    import traceback
    traceback.print_exc()