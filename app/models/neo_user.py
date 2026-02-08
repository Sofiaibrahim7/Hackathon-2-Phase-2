from neo4j import GraphDatabase
from typing import Optional, List
from datetime import datetime
import uuid
from passlib.context import CryptContext


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class NeoUser:
    def __init__(self, driver):
        self.driver = driver

    def _get_connection(self):
        return self.driver.session()

    def create_user(self, username: str, email: str, password: str) -> dict:
        """Create a new user with hashed password"""
        password_hash = pwd_context.hash(password)
        
        with self._get_connection() as session:
            result = session.run(
                """
                CREATE (u:User {
                    id: $id,
                    username: $username,
                    email: $email,
                    password_hash: $password_hash,
                    created_at: $created_at,
                    updated_at: $updated_at,
                    is_active: $is_active
                })
                RETURN u
                """,
                id=str(uuid.uuid4()),
                username=username,
                email=email,
                password_hash=password_hash,
                created_at=datetime.utcnow().isoformat(),
                updated_at=datetime.utcnow().isoformat(),
                is_active=True
            )
            
            user = result.single()["u"]
            return {
                "id": user["id"],
                "username": user["username"],
                "email": user["email"],
                "created_at": user["created_at"],
                "is_active": user["is_active"]
            }

    def get_user_by_username(self, username: str) -> Optional[dict]:
        """Get user by username"""
        with self._get_connection() as session:
            result = session.run(
                """
                MATCH (u:User {username: $username})
                RETURN u
                """,
                username=username
            )
            
            record = result.single()
            if record:
                user = record["u"]
                return {
                    "id": user["id"],
                    "username": user["username"],
                    "email": user["email"],
                    "password_hash": user["password_hash"],
                    "created_at": user["created_at"],
                    "updated_at": user["updated_at"],
                    "is_active": user["is_active"]
                }
            return None

    def get_user_by_id(self, user_id: str) -> Optional[dict]:
        """Get user by ID"""
        with self._get_connection() as session:
            result = session.run(
                """
                MATCH (u:User {id: $id})
                RETURN u
                """,
                id=user_id
            )
            
            record = result.single()
            if record:
                user = record["u"]
                return {
                    "id": user["id"],
                    "username": user["username"],
                    "email": user["email"],
                    "password_hash": user["password_hash"],
                    "created_at": user["created_at"],
                    "updated_at": user["updated_at"],
                    "is_active": user["is_active"]
                }
            return None

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against a hash"""
        return pwd_context.verify(plain_password, hashed_password)