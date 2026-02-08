from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .config import settings
from . import Base  # Import Base from the database module

# Use the database URL from settings
SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """
    Dependency to get database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """
    Create all database tables
    """
    # Import models to register them with Base before creating tables
    from .. import models  # noqa: F401
    Base.metadata.create_all(bind=engine)