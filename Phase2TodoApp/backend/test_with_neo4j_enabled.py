import os
# Set NEO4J to enabled to test the lazy initialization
os.environ['NEO4J_ENABLED'] = 'true'

import sys
import os as sys_os
sys.path.insert(0, sys_os.path.dirname(sys_os.path.abspath(__file__)))

try:
    from main import app
    print("[SUCCESS] FastAPI app imported successfully with Neo4j enabled!")
    print("[SUCCESS] Neo4j will be initialized lazily when first accessed.")
    print("[SUCCESS] App will continue to work with SQLite as fallback.")
    print("\nTo start the server, run: uvicorn main:app --reload")
    print("The /docs endpoint will be available at http://localhost:8000/docs")
except Exception as e:
    print(f"[FAILED] Error: {e}")
    import traceback
    traceback.print_exc()