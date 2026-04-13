import os
from collections.abc import Sequence
from typing import Any

import psycopg
from psycopg.rows import dict_row


DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "dbname": os.getenv("DB_NAME", "mydb"),
    "user": os.getenv("DB_USER", "myuser"),
    "password": os.getenv("DB_PASSWORD", "mypassword"),
}


def get_connection() -> psycopg.Connection:
    """Create a PostgreSQL connection using the current app settings."""
    return psycopg.connect(**DB_CONFIG, row_factory=dict_row)


def fetch_all(query: str, params: Sequence[Any] | dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Run a query and return all matching rows as dictionaries."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return cur.fetchall()


def fetch_one(query: str, params: Sequence[Any] | dict[str, Any] | None = None) -> dict[str, Any] | None:
    """Run a query and return the first row, or None if no row matches."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return cur.fetchone()
