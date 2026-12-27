"""SQLite database repository and zero-downtime migration layer for Queflow."""

from __future__ import annotations

import difflib
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Sequence, Tuple

from queflow.config import CATEGORIES, DEFAULT_DB_PATH, PRIORITIES
from queflow.models import DATETIME_FMT, NotificationRecord, TaskItem, now_local, parse_db_time


class TaskRepository:
    """Thread-safe SQLite repository backward-compatible with legacy tasks.db."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        self.db_path = str(db_path)
        self._lock = threading.RLock()
        self.ensure_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with self._lock:
            conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=15.0)
            conn.row_factory = sqlite3.Row
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()

    def ensure_schema(self) -> None:
        """Create base tables and apply non-destructive column migrations."""
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task TEXT NOT NULL,
                    time TEXT NOT NULL,
                    done INTEGER DEFAULT 0
                )
                """
            )
            existing_cols = {
                row["name"] for row in conn.execute("PRAGMA table_info(tasks)").fetchall()
            }
            migrations: Sequence[Tuple[str, str]] = (
                ("priority", "TEXT DEFAULT 'medium'"),
                ("category", "TEXT DEFAULT 'general'"),
                ("notes", "TEXT DEFAULT ''"),
                ("reminder_minutes", "INTEGER DEFAULT 15"),
                ("reminded_stage", "TEXT DEFAULT ''"),
                ("created_at", "TEXT DEFAULT ''"),
                ("updated_at", "TEXT DEFAULT ''"),
            )
            for col_name, col_spec in migrations:
                if col_name not in existing_cols:
                    conn.execute(f"ALTER TABLE tasks ADD COLUMN {col_name} {col_spec}")

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS notifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id INTEGER,
                    kind TEXT NOT NULL,
                    title TEXT NOT NULL,
                    message TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    is_read INTEGER DEFAULT 0
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS assistant_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    user_text TEXT NOT NULL,
                    intent TEXT NOT NULL,
                    assistant_reply TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    @staticmethod
    def _row_to_task(row: sqlite3.Row) -> TaskItem:
        keys = set(row.keys())
        return TaskItem(
            id=int(row["id"]),
            task=str(row["task"] or ""),
            time=str(row["time"]),
            done=int(row["done"] or 0),
            priority=str(row["priority"] or "medium") if "priority" in keys else "medium",
            category=str(row["category"] or "general") if "category" in keys else "general",
            notes=str(row["notes"] or "") if "notes" in keys else "",
            reminder_minutes=(
                int(row["reminder_minutes"])
                if ("reminder_minutes" in keys and row["reminder_minutes"] is not None)
                else 15
            ),
            reminded_stage=str(row["reminded_stage"] or "") if "reminded_stage" in keys else "",
            created_at=str(row["created_at"] or "") if "created_at" in keys else "",
            updated_at=str(row["updated_at"] or "") if "updated_at" in keys else "",
        )

