import os
from dotenv import load_dotenv
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

# -----------------------------
# DATABASE URL
# -----------------------------
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not set in environment variables")


# -----------------------------
# ENGINE
# -----------------------------
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,   # prevents stale connections
)


# -----------------------------
# SESSION FACTORY
# -----------------------------
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# -----------------------------
# BASE CLASS
# -----------------------------
Base = declarative_base()


# -----------------------------
# DEPENDENCY (FastAPI)
# -----------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()