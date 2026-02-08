import sqlite3
import hashlib
from datetime import datetime
import uuid

# SQLite database path
db_path = "todo_app.db"

# Connect to SQLite
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Test user data
username = "testuser123"
email = "testuser123@example.com"
password = "123456"

# Hash password
hashed_password = hashlib.sha256(password.encode()).hexdigest()

# Generate UUID for the user ID
user_id = str(uuid.uuid4())

# Format datetime as string to avoid deprecation warning
current_time = datetime.now().isoformat()

# Insert test user with the correct schema
cursor.execute("""INSERT INTO users (id, username, email, password_hash, created_at, updated_at, is_active)
                  VALUES (?, ?, ?, ?, ?, ?, ?)""",
               (user_id, username, email, hashed_password, current_time, current_time, 1))

conn.commit()
conn.close()

print("Test user added successfully!")