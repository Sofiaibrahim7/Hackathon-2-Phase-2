from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List, Optional
import jwt
from jwt import PyJWTError, ExpiredSignatureError
from datetime import datetime
from ..database.neo4j import get_neo4j_driver
from ..database.sqlite_fallback import SQLiteTodoManager
from ..database.db_selector import get_todo_manager, get_database_type, DatabaseType
from ..database.config import settings
from pydantic import BaseModel, Field
from neo4j import GraphDatabase
import os


router = APIRouter(prefix="/todos", tags=["Todos"])

security = HTTPBearer()


class TodoCreateRequest(BaseModel):
    title: str = Field(..., max_length=200)
    description: Optional[str] = None


class TodoUpdateRequest(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    is_completed: Optional[bool] = None


class TodoResponse(BaseModel):
    id: str
    title: str
    description: Optional[str]
    is_completed: bool
    owner_id: str
    created_at: str
    updated_at: str


class TodoListResponse(BaseModel):
    todos: List[TodoResponse]


def get_current_user_from_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get the current authenticated user from the JWT token."""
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

        # Return user info from the token payload
        return {"id": user_id, "username": username}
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


@router.post("/", response_model=TodoResponse)
async def create_todo(
    todo_data: TodoCreateRequest,
    current_user: dict = Depends(get_current_user_from_token)
):
    """Create a new todo for the authenticated user."""
    # Validate title is not empty
    if not todo_data.title.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Title cannot be empty"
        )

    db_type = get_database_type()
    
    if db_type == DatabaseType.NEO4J:
        driver = get_neo4j_driver()
        todo_manager = get_todo_manager(db_type, driver)
    else:  # SQLite
        todo_manager = get_todo_manager(db_type, "todo_app.db")

    # Create new todo with the current user as owner
    new_todo = todo_manager.create_todo(
        title=todo_data.title,
        description=todo_data.description,
        owner_id=current_user["id"]
    )

    if not new_todo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to create todo"
        )

    return TodoResponse(**new_todo)


@router.get("/", response_model=TodoListResponse)
async def get_todos(
    status: Optional[str] = Query(None, description="Filter by completion status: 'completed', 'pending', or 'all'"),
    current_user: dict = Depends(get_current_user_from_token)
):
    """Retrieve all todos for the authenticated user."""
    db_type = get_database_type()
    
    if db_type == DatabaseType.NEO4J:
        driver = get_neo4j_driver()
        todo_manager = get_todo_manager(db_type, driver)
    else:  # SQLite
        todo_manager = get_todo_manager(db_type, "todo_app.db")

    todos = todo_manager.get_todos_by_owner(current_user["id"], status)

    # Convert to response format
    todo_responses = [TodoResponse(**todo) for todo in todos]

    return TodoListResponse(todos=todo_responses)


@router.get("/{todo_id}", response_model=TodoResponse)
async def get_todo(
    todo_id: str,
    current_user: dict = Depends(get_current_user_from_token)
):
    """Retrieve a specific todo by ID for the authenticated user."""
    db_type = get_database_type()
    
    if db_type == DatabaseType.NEO4J:
        driver = get_neo4j_driver()
        todo_manager = get_todo_manager(db_type, driver)
    else:  # SQLite
        todo_manager = get_todo_manager(db_type, "todo_app.db")

    todo = todo_manager.get_todo_by_id_and_owner(todo_id, current_user["id"])

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found or unauthorized"
        )

    return TodoResponse(**todo)


@router.put("/{todo_id}", response_model=TodoResponse)
async def update_todo(
    todo_id: str,
    todo_data: TodoUpdateRequest,
    current_user: dict = Depends(get_current_user_from_token)
):
    """Update an existing todo for the authenticated user."""
    db_type = get_database_type()
    
    if db_type == DatabaseType.NEO4J:
        driver = get_neo4j_driver()
        todo_manager = get_todo_manager(db_type, driver)
    else:  # SQLite
        todo_manager = get_todo_manager(db_type, "todo_app.db")

    # Prepare update data
    update_data = {}
    if todo_data.title is not None:
        if not todo_data.title.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Title cannot be empty"
            )
        update_data["title"] = todo_data.title
    if todo_data.description is not None:
        update_data["description"] = todo_data.description
    if todo_data.is_completed is not None:
        update_data["is_completed"] = todo_data.is_completed

    updated_todo = todo_manager.update_todo(todo_id, current_user["id"], **update_data)

    if not updated_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found or unauthorized"
        )

    return TodoResponse(**updated_todo)


@router.delete("/{todo_id}")
async def delete_todo(
    todo_id: str,
    current_user: dict = Depends(get_current_user_from_token)
):
    """Delete a specific todo by ID for the authenticated user."""
    db_type = get_database_type()
    
    if db_type == DatabaseType.NEO4J:
        driver = get_neo4j_driver()
        todo_manager = get_todo_manager(db_type, driver)
    else:  # SQLite
        todo_manager = get_todo_manager(db_type, "todo_app.db")

    success = todo_manager.delete_todo(todo_id, current_user["id"])

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found or unauthorized"
        )

    return {"message": "Todo deleted successfully"}