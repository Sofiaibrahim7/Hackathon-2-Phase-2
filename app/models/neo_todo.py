from neo4j import GraphDatabase
from typing import Optional, List
from datetime import datetime
import uuid


class NeoTodo:
    def __init__(self, driver):
        self.driver = driver

    def _get_connection(self):
        return self.driver.session()

    def create_todo(self, title: str, description: Optional[str], owner_id: str) -> dict:
        """Create a new todo for a user"""
        with self._get_connection() as session:
            result = session.run(
                """
                MATCH (u:User {id: $owner_id})
                WHERE u.is_active = true
                CREATE (t:Todo {
                    id: $id,
                    title: $title,
                    description: $description,
                    is_completed: $is_completed,
                    created_at: $created_at,
                    updated_at: $updated_at
                })
                CREATE (u)-[:OWNS]->(t)
                RETURN t, u.username AS owner_username
                """,
                id=str(uuid.uuid4()),
                title=title,
                description=description,
                is_completed=False,
                created_at=datetime.utcnow().isoformat(),
                updated_at=datetime.utcnow().isoformat(),
                owner_id=owner_id
            )
            
            record = result.single()
            if record:
                todo = record["t"]
                return {
                    "id": todo["id"],
                    "title": todo["title"],
                    "description": todo["description"],
                    "is_completed": todo["is_completed"],
                    "owner_id": owner_id,
                    "created_at": todo["created_at"],
                    "updated_at": todo["updated_at"]
                }
            return None

    def get_todos_by_owner(self, owner_id: str, status: Optional[str] = None) -> List[dict]:
        """Get all todos for a specific user, optionally filtered by status"""
        with self._get_connection() as session:
            query = """
                MATCH (u:User {id: $owner_id})-[:OWNS]->(t:Todo)
                WHERE u.is_active = true
            """
            
            params = {"owner_id": owner_id}
            
            if status:
                if status.lower() == "completed":
                    query += " AND t.is_completed = true"
                elif status.lower() == "pending":
                    query += " AND t.is_completed = false"
            
            query += " RETURN t ORDER BY t.created_at DESC"
            
            result = session.run(query, **params)
            
            todos = []
            for record in result:
                todo = record["t"]
                todos.append({
                    "id": todo["id"],
                    "title": todo["title"],
                    "description": todo["description"],
                    "is_completed": todo["is_completed"],
                    "owner_id": owner_id,
                    "created_at": todo["created_at"],
                    "updated_at": todo["updated_at"]
                })
            
            return todos

    def get_todo_by_id_and_owner(self, todo_id: str, owner_id: str) -> Optional[dict]:
        """Get a specific todo by ID and owner ID"""
        with self._get_connection() as session:
            result = session.run(
                """
                MATCH (u:User {id: $owner_id})-[:OWNS]->(t:Todo {id: $todo_id})
                WHERE u.is_active = true
                RETURN t
                """,
                todo_id=todo_id,
                owner_id=owner_id
            )
            
            record = result.single()
            if record:
                todo = record["t"]
                return {
                    "id": todo["id"],
                    "title": todo["title"],
                    "description": todo["description"],
                    "is_completed": todo["is_completed"],
                    "owner_id": owner_id,
                    "created_at": todo["created_at"],
                    "updated_at": todo["updated_at"]
                }
            return None

    def update_todo(self, todo_id: str, owner_id: str, **kwargs) -> Optional[dict]:
        """Update a todo by ID for a specific owner"""
        with self._get_connection() as session:
            # Build the SET clause dynamically
            set_clauses = []
            params = {"todo_id": todo_id, "owner_id": owner_id, "updated_at": datetime.utcnow().isoformat()}
            
            for key, value in kwargs.items():
                if key in ["title", "description", "is_completed"]:
                    set_clauses.append(f"t.{key} = ${key}")
                    params[key] = value
            
            if not set_clauses:
                return None
                
            set_clause = ", ".join(set_clauses)
            set_clause += ", t.updated_at = $updated_at"
            
            query = f"""
                MATCH (u:User {{id: $owner_id}})-[:OWNS]->(t:Todo {{id: $todo_id}})
                WHERE u.is_active = true
                SET {set_clause}
                RETURN t
            """
            
            result = session.run(query, **params)
            record = result.single()
            
            if record:
                todo = record["t"]
                return {
                    "id": todo["id"],
                    "title": todo["title"],
                    "description": todo["description"],
                    "is_completed": todo["is_completed"],
                    "owner_id": owner_id,
                    "created_at": todo["created_at"],
                    "updated_at": todo["updated_at"]
                }
            return None

    def delete_todo(self, todo_id: str, owner_id: str) -> bool:
        """Delete a todo by ID for a specific owner"""
        with self._get_connection() as session:
            result = session.run(
                """
                MATCH (u:User {id: $owner_id})-[:OWNS]->(t:Todo {id: $todo_id})
                WHERE u.is_active = true
                DETACH DELETE t
                RETURN count(t) AS deleted_count
                """,
                todo_id=todo_id,
                owner_id=owner_id
            )
            
            record = result.single()
            return record["deleted_count"] > 0