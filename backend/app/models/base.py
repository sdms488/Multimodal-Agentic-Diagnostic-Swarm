from datetime import datetime
from pathlib import Path
from typing import Generator, Optional

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session as SQLAlchemySession
from sqlalchemy.orm import sessionmaker

from app.config import get_settings

settings = get_settings()
SYNC_DB_PATH = Path(settings.SYNC_DATABASE_PATH)
SYNC_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
SQLALCHEMY_SYNC_URL = f"sqlite:///{SYNC_DB_PATH.as_posix()}"

engine = create_engine(
    SQLALCHEMY_SYNC_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Session = SessionLocal

Base = declarative_base()


def get_db() -> Generator[SQLAlchemySession, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def seed_if_empty() -> Optional["Company"]:
    from app.models.machines import Company

    db = SessionLocal()
    try:
        if db.query(Company).count() == 0:
            company = Company(name="Default Company")
            db.add(company)
            db.commit()
            db.refresh(company)
            return company
        return db.query(Company).first()
    finally:
        db.close()
