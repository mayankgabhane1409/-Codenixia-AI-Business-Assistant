<!---->
## `database.py`
<!---->
```python
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any
<!---->
from config import get_setting
<!---->

def database_path() -> str:
    return get_setting("DB_PATH", "leads.db")
<!---->

def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(database_path())
    connection.row_factory = sqlite3.Row
    return connection
<!---->

def init_db() -> None:
    """Create database tables if they do not already exist."""
    path = database_path()
    folder = os.path.dirname(path)
<!---->
    if folder:
        os.makedirs(folder, exist_ok=True)
<!---->
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                interest TEXT,
                message TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
<!---->
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                details TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
<!---->
        connection.commit()
<!---->

def save_lead(
    name: str,
    email: str,
    phone: str,
    interest: str,
    message: str,
) -> int:
    """Save a lead and log the form submission."""
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
<!---->
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO leads (name, email, phone, interest, message, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (name, email, phone, interest, message, now),
        )
<!---->
        lead_id = int(cursor.lastrowid)
<!---->
        connection.execute(
            """
            INSERT INTO activity_logs (event_type, details, created_at)
            VALUES (?, ?, ?)
            """,
            ("lead_created", f"New lead submitted: {name}", now),
        )
<!---->
        connection.commit()
        return lead_id
<!---->

def log_event(event_type: str, details: str) -> None:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
<!---->
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO activity_logs (event_type, details, created_at)
            VALUES (?, ?, ?)
            """,
            (event_type, details, now),
        )
        connection.commit()
<!---->

def get_leads() -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, name, email, phone, interest, message, created_at
            FROM leads
            ORDER BY id DESC
            """
        ).fetchall()
<!---->
    return [dict(row) for row in rows]
<!---->

def get_activity_logs(limit: int = 100) -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT event_type, details, created_at
            FROM activity_logs
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
<!---->
    return [dict(row) for row in rows]
