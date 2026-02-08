from neo4j import GraphDatabase
from .config import settings


class Neo4jConnection:
    def __init__(self):
        self.driver = None

    def connect(self):
        """Initialize the Neo4j driver"""
        try:
            self.driver = GraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
            # Test the connection
            with self.driver.session() as session:
                session.run("RETURN 1")
            print("Connected to Neo4j successfully!")
        except Exception as e:
            print(f"Failed to connect to Neo4j: {e}")
            raise

    def close(self):
        """Close the Neo4j driver"""
        if self.driver:
            self.driver.close()

    def get_driver(self):
        """Get the Neo4j driver instance"""
        if not self.driver:
            self.connect()
        return self.driver


# Global instance
neo4j_conn = Neo4jConnection()


def get_neo4j_driver():
    """Dependency to get Neo4j driver"""
    return neo4j_conn.get_driver()


def close_neo4j_driver():
    """Close the Neo4j driver when shutting down"""
    neo4j_conn.close()