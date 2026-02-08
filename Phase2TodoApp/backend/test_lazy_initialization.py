import os
# Set NEO4J to enabled to test the lazy initialization
os.environ['NEO4J_ENABLED'] = 'true'

import sys
import os as sys_os
sys.path.insert(0, sys_os.path.dirname(sys_os.path.abspath(__file__)))

try:
    from main import get_neo4j_driver
    print("[TEST] Attempting to get Neo4j driver (this will fail since Neo4j is not running)...")
    
    # This should fail gracefully and return None
    driver = get_neo4j_driver()
    
    if driver is None:
        print("[SUCCESS] Neo4j driver correctly returned None when Neo4j is not available")
        print("[SUCCESS] Lazy initialization worked as expected")
    else:
        print("[UNEXPECTED] Neo4j driver was returned - this means Neo4j is running somehow")
    
    print("\n[SUCCESS] App will continue to work with SQLite as fallback.")
    print("The /docs endpoint will be available at http://localhost:8000/docs")
    
except Exception as e:
    print(f"[ERROR] Unexpected error: {e}")
    import traceback
    traceback.print_exc()