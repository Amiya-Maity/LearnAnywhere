from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core.config import settings

# Create the engine (talks to Postgres)
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # checks connection is alive before using
)

# Session factory (each request gets its own session)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Base class that all our models will inherit from
Base = declarative_base()


# Dependency for FastAPI routes (gives a DB session, closes it after)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()