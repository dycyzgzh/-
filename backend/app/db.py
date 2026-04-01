from __future__ import annotations

from pathlib import Path
from typing import Generator

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

ENV_FILE = str(Path(__file__).resolve().parents[1] / ".env")


class Settings(BaseSettings):
    MYSQL_HOST: str = Field(default="127.0.0.1", validation_alias=AliasChoices("MYSQL_HOST", "DB_HOST"))
    MYSQL_PORT: int = Field(default=3306, validation_alias=AliasChoices("MYSQL_PORT", "DB_PORT"))
    MYSQL_USER: str = Field(default="root", validation_alias=AliasChoices("MYSQL_USER", "DB_USERNAME"))
    MYSQL_PASSWORD: str = Field(default="root", validation_alias=AliasChoices("MYSQL_PASSWORD", "DB_PASSWORD"))
    MYSQL_DB: str = Field(default="rc_jacket_calc", validation_alias=AliasChoices("MYSQL_DB", "DB_DATABASE"))

    class Config:
        env_file = ENV_FILE
        extra = "ignore"


settings = Settings()

DATABASE_URL = (
    f"mysql+pymysql://{settings.MYSQL_USER}:{settings.MYSQL_PASSWORD}"
    f"@{settings.MYSQL_HOST}:{settings.MYSQL_PORT}/{settings.MYSQL_DB}"
    f"?charset=utf8mb4"
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
