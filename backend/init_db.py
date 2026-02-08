import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import Base, User, get_password_hash

# Create database and tables
SQLALCHEMY_DATABASE_URL = "sqlite:///./todo_app.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    # Create tables
    Base.metadata.create_all(bind=engine)

    # Create demo users
    db = SessionLocal()

    # Check if users already exist
    existing_users = db.query(User).count()
    if existing_users > 0:
        print("Database already initialized with users.")
        db.close()
        return

    # Create demo users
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
        hashed_password = get_password_hash(user_data["password"])
        user = User(
            username=user_data["username"],
            email=user_data["email"],
            hashed_password=hashed_password
        )
        db.add(user)

    db.commit()
    db.close()
    print("Database initialized with demo users.")

if __name__ == "__main__":
    init_db()