from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from jwt import PyJWTError, ExpiredSignatureError
from datetime import datetime, timedelta
from typing import Optional
from ..database.db_selector import get_database_type, DatabaseType
from ..database.config import settings
from pydantic import BaseModel
from passlib.context import CryptContext
import os

router = APIRouter(prefix="/auth", tags=["Authentication"])

security = HTTPBearer()

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Determine database type
db_type = get_database_type()

if db_type == DatabaseType.NEO4J:
    from ..database.neo4j import get_neo4j_driver
    from ..models.neo_user import NeoUser
    from neo4j import GraphDatabase
else:
    from ..database.sqlite_fallback import SQLiteUserManager
    from sqlalchemy.orm import Session
    from ..database.init_db import get_db


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str


class ValidateResponse(BaseModel):
    user_id: str
    username: str


@router.post("/register", response_model=LoginResponse)
async def register(
    register_data: RegisterRequest
):
    """
    Register a new user and return JWT token.
    """
    if db_type == DatabaseType.NEO4J:
        from ..database.neo4j import get_neo4j_driver
        from ..models.neo_user import NeoUser
        driver = get_neo4j_driver()
        neo_user = NeoUser(driver)

        # Check if user already exists
        existing_user = neo_user.get_user_by_username(register_data.username)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already taken"
            )

        # Create new user
        user = neo_user.create_user(
            username=register_data.username,
            email=register_data.email,
            password=register_data.password
        )

        user_id = user["id"]
        username = user["username"]
    else:
        from ..database.sqlite_fallback import SQLiteUserManager
        from ..database.init_db import get_db

        db = next(get_db())
        sqlite_user_manager = SQLiteUserManager(db)

        # Check if user already exists
        existing_user = sqlite_user_manager.get_user_by_username(register_data.username)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already taken"
            )

        # Create new user
        user = sqlite_user_manager.create_user(
            username=register_data.username,
            email=register_data.email,
            password=register_data.password
        )

        user_id = str(user.id)  # Convert to string to match Neo4j format
        username = user.username

    # Create JWT access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt.encode({
        "sub": user_id,
        "username": username,
        "exp": datetime.utcnow() + access_token_expires
    }, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

    return LoginResponse(access_token=access_token, token_type="bearer")


@router.post("/login", response_model=LoginResponse)
async def login(
    login_data: LoginRequest
):
    """
    Authenticate user and return JWT token.
    """
    if db_type == DatabaseType.NEO4J:
        from ..database.neo4j import get_neo4j_driver
        from ..models.neo_user import NeoUser
        driver = get_neo4j_driver()
        neo_user = NeoUser(driver)

        # Find user by username
        user = neo_user.get_user_by_username(login_data.username)

        if not user or not neo_user.verify_password(login_data.password, user["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password"
            )

        if not user["is_active"]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Inactive user"
            )

        user_id = user["id"]
        username = user["username"]
    else:
        from ..database.sqlite_fallback import SQLiteUserManager
        from ..database.init_db import get_db

        db = next(get_db())
        sqlite_user_manager = SQLiteUserManager(db)

        # Find user by username
        user = sqlite_user_manager.get_user_by_username(login_data.username)

        if not user or not sqlite_user_manager.verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password"
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Inactive user"
            )

        user_id = str(user.id)  # Convert to string to match Neo4j format
        username = user.username

    # Create JWT access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt.encode({
        "sub": user_id,
        "username": username,
        "exp": datetime.utcnow() + access_token_expires
    }, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

    return LoginResponse(access_token=access_token, token_type="bearer")


@router.get("/validate", response_model=ValidateResponse)
async def validate_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Validate JWT token and return user context.
    """
    token = credentials.credentials

    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        user_id = payload.get("sub")
        username = payload.get("username")

        if not user_id or not username:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )

        # Verify user still exists and is active
        if db_type == DatabaseType.NEO4J:
            from ..database.neo4j import get_neo4j_driver
            from ..models.neo_user import NeoUser
            driver = get_neo4j_driver()
            neo_user = NeoUser(driver)
            user = neo_user.get_user_by_id(user_id)
            if not user or not user["is_active"]:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found or inactive"
                )
        else:
            from ..database.sqlite_fallback import SQLiteUserManager
            from ..database.init_db import get_db

            db = next(get_db())
            sqlite_user_manager = SQLiteUserManager(db)
            user = sqlite_user_manager.get_user_by_id(int(user_id))
            if not user or not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found or inactive"
                )

        return ValidateResponse(user_id=user_id, username=username)

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Logout user (placeholder - in a real implementation, you might maintain a blacklist).
    Requires valid JWT token in Authorization header.
    """
    # In a real implementation, you might maintain a token blacklist
    # For this implementation, we just ensure the client removes the token
    return {}