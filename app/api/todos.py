from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List, Optional
import jwt
from jwt import PyJWTError, ExpiredSignatureError
from datetime import datetime
from sqlalchemy.orm import Session
from ..database.init_db import get_db
from ..models.todo import Todo as TodoModel
from ..models.user import User as UserModel
from ..database.config import settings
from pydantic import BaseModel, Field
from uuid import UUID
import uuid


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


def get_current_user_from_token(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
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

        # Verify user exists in database
        user = db.query(UserModel).filter(UserModel.id == UUID(user_id)).first()
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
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
    current_user: dict = Depends(get_current_user_from_token),
    db: Session = Depends(get_db)
):
    """Create a new todo for the authenticated user."""
    # Validate title is not empty
    if not todo_data.title.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Title cannot be empty"
        )

    # Create new todo with the current user as owner
    new_todo = TodoModel(
        title=todo_data.title,
        description=todo_data.description,
        owner_id=UUID(current_user["id"])
    )

    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)

    # Convert to response format
    return TodoResponse(
        id=str(new_todo.id),
        title=new_todo.title,
        description=new_todo.description,
        is_completed=new_todo.is_completed,
        owner_id=str(new_todo.owner_id),
        created_at=new_todo.created_at.isoformat(),
        updated_at=new_todo.updated_at.isoformat()
    )


@router.get("/", response_model=TodoListResponse)
async def get_todos(
    status: Optional[str] = Query(None, description="Filter by completion status: 'completed', 'pending', or 'all'"),
    current_user: dict = Depends(get_current_user_from_token),
    db: Session = Depends(get_db)
):
    """Retrieve all todos for the authenticated user."""
    query = db.query(TodoModel).filter(TodoModel.owner_id == UUID(current_user["id"]))

    if status:
        if status.lower() == "completed":
            query = query.filter(TodoModel.is_completed == True)
        elif status.lower() == "pending":
            query = query.filter(TodoModel.is_completed == False)

    todos = query.order_by(TodoModel.created_at.desc()).all()

    # Convert to response format
    todo_responses = [
        TodoResponse(
            id=str(todo.id),
            title=todo.title,
            description=todo.description,
            is_completed=todo.is_completed,
            owner_id=str(todo.owner_id),
            created_at=todo.created_at.isoformat(),
            updated_at=todo.updated_at.isoformat()
        )
        for todo in todos
    ]

    return TodoListResponse(todos=todo_responses)


@router.get("/{todo_id}", response_model=TodoResponse)
async def get_todo(
    todo_id: str,
    current_user: dict = Depends(get_current_user_from_token),
    db: Session = Depends(get_db)
):
    """Retrieve a specific todo by ID for the authenticated user."""
    todo = db.query(TodoModel).filter(
        TodoModel.id == UUID(todo_id),
        TodoModel.owner_id == UUID(current_user["id"])
    ).first()

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found or unauthorized"
        )

    return TodoResponse(
        id=str(todo.id),
        title=todo.title,
        description=todo.description,
        is_completed=todo.is_completed,
        owner_id=str(todo.owner_id),
        created_at=todo.created_at.isoformat(),
        updated_at=todo.updated_at.isoformat()
    )


@router.put("/{todo_id}", response_model=TodoResponse)
async def update_todo(
    todo_id: str,
    todo_data: TodoUpdateRequest,
    current_user: dict = Depends(get_current_user_from_token),
    db: Session = Depends(get_db)
):
    """Update an existing todo for the authenticated user."""
    # Find the todo that belongs to the current user
    todo = db.query(TodoModel).filter(
        TodoModel.id == UUID(todo_id),
        TodoModel.owner_id == UUID(current_user["id"])
    ).first()

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found or unauthorized"
        )

    # Prepare update data
    if todo_data.title is not None:
        if not todo_data.title.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Title cannot be empty"
            )
        todo.title = todo_data.title
    if todo_data.description is not None:
        todo.description = todo_data.description
    if todo_data.is_completed is not None:
        todo.is_completed = todo_data.is_completed

    db.commit()
    db.refresh(todo)

    return TodoResponse(
        id=str(todo.id),
        title=todo.title,
        description=todo.description,
        is_completed=todo.is_completed,
        owner_id=str(todo.owner_id),
        created_at=todo.created_at.isoformat(),
        updated_at=todo.updated_at.isoformat()
    )


@router.delete("/{todo_id}")
async def delete_todo(
    todo_id: str,
    current_user: dict = Depends(get_current_user_from_token),
    db: Session = Depends(get_db)
):
    """Delete a specific todo by ID for the authenticated user."""
    # Find the todo that belongs to the current user
    todo = db.query(TodoModel).filter(
        TodoModel.id == UUID(todo_id),
        TodoModel.owner_id == UUID(current_user["id"])
    ).first()

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found or unauthorized"
        )

    db.delete(todo)
    db.commit()

    return {"message": "Todo deleted successfully"}