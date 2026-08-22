from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
DATABASE_URL= os.getenv("DATABASE_URL", "postgresql://postgres:postgres@db:5432/app")

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)
def get_db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()