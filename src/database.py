from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from src.config import get_settings

# Retrieve application settings
settings = get_settings()

# Define the database URL (defaulting to SQLite if not provided)
SQLALCHEMY_DATABASE_URL = settings.database_url

# Create the SQLAlchemy engine to interact with the database
# connect_args={"check_same_thread": False} is required only for SQLite
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Create a session factory to handle database transactions
# autocommit=False: ensure we explicitly commit transactions
# autoflush=False: do not flush changes automatically
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all ORM models to inherit from
Base = declarative_base()

def get_db():
    """
    Dependency to provide a database session to FastAPI routes.
    The session is yielded and automatically closed when the request finishes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
