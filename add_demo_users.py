#!/usr/bin/env python3
"""
Script to add demo users to the database as mentioned in the README
Demo users:
- User 1: Username: `testuser`, Password: `password123`
- User 2: Username: `demo`, Password: `demo123`
"""

import sqlite3
import hashlib
from datetime import datetime
import uuid
import os

# Database path
db_path = "todo_app.db"

def hash_password_sha256(password: str) -> str:
    """Hash a password using SHA256 (consistent with sqlite_fallback.py)"""
    return hashlib.sha256(password.encode()).hexdigest()

def add_demo_users():
    """Add demo users to the database"""
    # Connect to SQLite
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create users table if it doesn't exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            is_active BOOLEAN NOT NULL DEFAULT 1
        )
    """)
    
    conn.commit()

    # Demo users from README
    demo_users = [
        {
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "password123"
        },
        {
            "username": "demo",
            "email": "demo@example.com",
            "password": "demo123"
        }
    ]

    for user_data in demo_users:
        username = user_data["username"]
        email = user_data["email"]
        password = user_data["password"]
        
        # Hash password
        hashed_password = hash_password_sha256(password)

        # Generate UUID for the user ID
        user_id = str(uuid.uuid4())

        # Format datetime as string
        current_time = datetime.now().isoformat()

        try:
            # Insert demo user
            cursor.execute("""INSERT INTO users (id, username, email, password_hash, created_at, updated_at, is_active)
                              VALUES (?, ?, ?, ?, ?, ?, ?)""",
                           (user_id, username, email, hashed_password, current_time, current_time, 1))
            
            print(f"Added demo user: {username}")
        except sqlite3.IntegrityError as e:
            if "username" in str(e):
                print(f"User {username} already exists, skipping...")
            elif "email" in str(e):
                print(f"Email {email} already exists, skipping...")
            else:
                print(f"Error adding user {username}: {e}")

    conn.commit()
    conn.close()

    print("\nDemo users have been added successfully!")
    print("\nDemo Credentials:")
    print("- User 1: Username: `testuser`, Password: `password123`")
    print("- User 2: Username: `demo`, Password: `demo123`")

if __name__ == "__main__":
    add_demo_users()