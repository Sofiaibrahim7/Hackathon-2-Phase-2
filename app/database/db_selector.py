"""
Configuration for database selection - allows switching between Neo4j and SQLite
"""
from enum import Enum
from typing import Union
from ..models.neo_user import NeoUser
from ..models.neo_todo import NeoTodo
from .sqlite_fallback import SQLiteUserManager, SQLiteTodoManager


class DatabaseType(Enum):
    NEO4J = "neo4j"
    SQLITE = "sqlite"


def get_user_manager(db_type: DatabaseType, db_connection):
    """
    Factory function to get the appropriate user manager based on database type
    """
    if db_type == DatabaseType.NEO4J:
        return NeoUser(db_connection)
    elif db_type == DatabaseType.SQLITE:
        return SQLiteUserManager(db_connection)
    else:
        raise ValueError(f"Unsupported database type: {db_type}")


def get_todo_manager(db_type: DatabaseType, db_connection):
    """
    Factory function to get the appropriate todo manager based on database type
    """
    if db_type == DatabaseType.NEO4J:
        return NeoTodo(db_connection)
    elif db_type == DatabaseType.SQLITE:
        return SQLiteTodoManager(db_connection)
    else:
        raise ValueError(f"Unsupported database type: {db_type}")


def get_database_type() -> DatabaseType:
    """
    Determine which database type to use based on environment/config
    This could be extended to check environment variables or config files
    """
    import os
    db_choice = os.getenv("DB_TYPE", "neo4j").lower()

    if db_choice == "sqlite":
        return DatabaseType.SQLITE
    else:
        # Default to Neo4j
        return DatabaseType.NEO4J