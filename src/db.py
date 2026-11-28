"""Shared DB engine helper."""

from functools import cache

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from src.utils.env_vars import get_int_env, get_str_env


def get_database_url(db_name: str | None = None) -> str:
    host = get_str_env("DB_HOST", "localhost")
    port = get_int_env("DB_PORT", 5432)
    user = get_str_env("DB_USER", "postgres")
    password = get_str_env("DB_PASSWORD", "")
    name = db_name or get_str_env("DB_NAME", "ngtrader_dev")
    return f"postgresql://{user}:{password}@{host}:{port}/{name}"


@cache
def get_engine(db_name: str | None = None) -> Engine:
    return create_engine(
        get_database_url(db_name),
        pool_pre_ping=True,
        pool_size=get_int_env("DB_POOL_SIZE", 5),
        max_overflow=get_int_env("DB_MAX_OVERFLOW", 10),
        pool_timeout=get_int_env("DB_POOL_TIMEOUT_SECONDS", 30),
    )
