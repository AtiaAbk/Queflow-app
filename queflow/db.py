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

    def add_task(
        self,
        name: str,
        task_time: str | datetime,
        priority: str = "medium",
        category: str = "general",
        notes: str = "",
        reminder_minutes: int = 15,
    ) -> TaskItem:
        clean_name = name.strip()
        if not clean_name:
            raise ValueError("Task name cannot be empty.")

        if isinstance(task_time, datetime):
            time_str = task_time.strftime(DATETIME_FMT)
        else:
            dt = parse_db_time(task_time)
            time_str = dt.strftime(DATETIME_FMT)

        norm_priority = priority.lower().strip() if priority else "medium"
        if norm_priority not in PRIORITIES:
            norm_priority = "medium"

        norm_category = category.lower().strip() if category else "general"
        if norm_category not in CATEGORIES:
            norm_category = "general"

        stamp = now_local().strftime(DATETIME_FMT)
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO tasks (
                    task, time, done, priority, category, notes,
                    reminder_minutes, reminded_stage, created_at, updated_at
                )
                VALUES (?, ?, 0, ?, ?, ?, ?, '', ?, ?)
                """,
                (
                    clean_name,
                    time_str,
                    norm_priority,
                    norm_category,
                    notes.strip(),
                    max(0, int(reminder_minutes)),
                    stamp,
                    stamp,
                ),
            )
            task_id = int(cur.lastrowid)

        created = self.get_task_by_id(task_id)
        if created is None:
            raise RuntimeError("Failed to retrieve newly created task.")
        return created

    def get_task_by_id(self, task_id: int) -> Optional[TaskItem]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE id = ?", (int(task_id),)).fetchone()
            return self._row_to_task(row) if row else None

    def list_tasks(
        self,
        status: Optional[str] = None,
        search: Optional[str] = None,
        priority: Optional[str] = None,
        category: Optional[str] = None,
        reference: Optional[datetime] = None,
    ) -> List[TaskItem]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM tasks ORDER BY time ASC, id ASC").fetchall()
        items = [self._row_to_task(r) for r in rows]

        ref = reference or now_local()
        if status and status.lower() != "all":
            wanted = status.lower()
            items = [t for t in items if t.status_key(ref) == wanted]
        if priority and priority.lower() != "all":
            wanted_p = priority.lower()
            items = [t for t in items if t.priority.lower() == wanted_p]
        if category and category.lower() != "all":
            wanted_c = category.lower()
            items = [t for t in items if t.category.lower() == wanted_c]
        if search and search.strip():
            needle = search.strip().lower()
            items = [
                t
                for t in items
                if needle in t.task.lower()
                or needle in t.notes.lower()
                or needle in t.category.lower()
            ]
        return items

    def find_best_match(
        self,
        query: Optional[str] = None,
        task_id: Optional[int] = None,
        prefer_pending: bool = True,
    ) -> Optional[TaskItem]:
        """Find a task by explicit ID, exact substring, or fuzzy title similarity."""
        if task_id is not None:
            found = self.get_task_by_id(task_id)
            if found:
                return found

        if not query or not query.strip():
            return None

        needle = query.strip().lower()
        if needle.startswith("#") and needle[1:].isdigit():
            found = self.get_task_by_id(int(needle[1:]))
            if found:
                return found
        if needle.isdigit():
            found = self.get_task_by_id(int(needle))
            if found:
                return found

        all_tasks = self.list_tasks()
        if not all_tasks:
            return None

        candidates = sorted(
            all_tasks,
            key=lambda t: (t.is_done if prefer_pending else False, t.scheduled_dt),
        )

        # 1. Exact case-insensitive match
        for item in candidates:
            if item.task.lower() == needle:
                return item

        # 2. Substring match
        for item in candidates:
            if needle in item.task.lower() or item.task.lower() in needle:
                return item

        # 3. Fuzzy sequence ratio
        scored: List[Tuple[float, TaskItem]] = []
        for item in candidates:
            ratio = difflib.SequenceMatcher(None, needle, item.task.lower()).ratio()
            bonus = 0.05 if (prefer_pending and not item.is_done) else 0.0
            scored.append((ratio + bonus, item))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        best_score, best_task = scored[0]
        return best_task if best_score >= 0.48 else None

    def mark_done(self, task_id: int, done: bool = True) -> Optional[TaskItem]:
        stamp = now_local().strftime(DATETIME_FMT)
        with self._connect() as conn:
            conn.execute(
                "UPDATE tasks SET done = ?, updated_at = ? WHERE id = ?",
                (1 if done else 0, stamp, int(task_id)),
            )
        return self.get_task_by_id(task_id)

    def update_task(
        self,
        task_id: int,
        name: Optional[str] = None,
        task_time: Optional[str | datetime] = None,
        priority: Optional[str] = None,
        category: Optional[str] = None,
        notes: Optional[str] = None,
        reminder_minutes: Optional[int] = None,
    ) -> Optional[TaskItem]:
        existing = self.get_task_by_id(task_id)
        if not existing:
            return None

        new_name = name.strip() if (name and name.strip()) else existing.task
        if isinstance(task_time, datetime):
            new_time = task_time.strftime(DATETIME_FMT)
        elif isinstance(task_time, str) and task_time.strip():
            new_time = parse_db_time(task_time).strftime(DATETIME_FMT)
        else:
            new_time = existing.time

        new_priority = (
            priority.lower().strip()
            if (priority and priority.lower().strip() in PRIORITIES)
            else existing.priority
        )
        new_category = (
            category.lower().strip()
            if (category and category.lower().strip() in CATEGORIES)
            else existing.category
        )
        new_notes = notes if notes is not None else existing.notes
        new_rem = int(reminder_minutes) if reminder_minutes is not None else existing.reminder_minutes
        # Reset reminder stage whenever scheduled time changes
        new_stage = "" if new_time != existing.time else existing.reminded_stage
        stamp = now_local().strftime(DATETIME_FMT)

        with self._connect() as conn:
            conn.execute(
                """
                UPDATE tasks
                SET task = ?, time = ?, priority = ?, category = ?, notes = ?,
                    reminder_minutes = ?, reminded_stage = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    new_name,
                    new_time,
                    new_priority,
                    new_category,
                    new_notes,
                    new_rem,
                    new_stage,
                    stamp,
                    int(task_id),
                ),
            )
        return self.get_task_by_id(task_id)

    def snooze_task(
        self,
        task_id: int,
        minutes: int = 15,
        reference: Optional[datetime] = None,
    ) -> Optional[TaskItem]:
        existing = self.get_task_by_id(task_id)
        if not existing:
            return None
        ref = reference or now_local()
        base = max(existing.scheduled_dt, ref)
        new_dt = base + timedelta(minutes=max(1, int(minutes)))
        return self.update_task(task_id, task_time=new_dt)

    def set_reminded_stage(self, task_id: int, stage: str) -> None:
        stamp = now_local().strftime(DATETIME_FMT)
        with self._connect() as conn:
            conn.execute(
                "UPDATE tasks SET reminded_stage = ?, updated_at = ? WHERE id = ?",
                (stage, stamp, int(task_id)),
            )

    def delete_task(self, task_id: int) -> Optional[TaskItem]:
        existing = self.get_task_by_id(task_id)
        if not existing:
            return None
        with self._connect() as conn:
            conn.execute("DELETE FROM tasks WHERE id = ?", (int(task_id),))
        return existing

    def bulk_delete(self, scope: str, reference: Optional[datetime] = None) -> int:
        """Delete tasks in bulk by scope: 'done', 'expired', or 'all'."""
        scope_key = scope.lower().strip()
        tasks = self.list_tasks()
        ref = reference or now_local()
        if scope_key in ("done", "completed"):
            ids = [t.id for t in tasks if t.is_done]
        elif scope_key in ("expired", "overdue"):
            ids = [t.id for t in tasks if t.is_expired(ref)]
        elif scope_key == "all":
            ids = [t.id for t in tasks]
        else:
            return 0

        if not ids:
            return 0
        placeholders = ",".join("?" for _ in ids)
        with self._connect() as conn:
            conn.execute(f"DELETE FROM tasks WHERE id IN ({placeholders})", ids)
        return len(ids)

    def get_metrics(self, reference: Optional[datetime] = None) -> Dict[str, int | float]:
        ref = reference or now_local()
        tasks = self.list_tasks()
        total = len(tasks)
        done = sum(1 for t in tasks if t.is_done)
        expired = sum(1 for t in tasks if t.is_expired(ref))
        pending = sum(1 for t in tasks if t.is_pending(ref))
        due_soon = sum(1 for t in tasks if t.is_pending(ref) and t.minutes_remaining(ref) <= 30)
        high_priority_pending = sum(
            1 for t in tasks if t.is_pending(ref) and t.priority in ("high", "urgent")
        )
        completion_rate = round((done / total) * 100.0, 1) if total > 0 else 0.0
        return {
            "total": total,
            "done": done,
            "pending": pending,
            "expired": expired,
            "due_soon": due_soon,
            "high_priority_pending": high_priority_pending,
            "completion_rate": completion_rate,
        }

    # ── Notifications & Assistant Conversation History ──

    def log_notification(
        self,
        kind: str,
        title: str,
        message: str,
        task_id: Optional[int] = None,
    ) -> NotificationRecord:
        stamp = now_local().strftime(DATETIME_FMT)
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO notifications (task_id, kind, title, message, created_at, is_read)
                VALUES (?, ?, ?, ?, ?, 0)
                """,
                (task_id, kind, title, message, stamp),
            )
            notif_id = int(cur.lastrowid)
        return NotificationRecord(
            id=notif_id,
            task_id=task_id,
            kind=kind,
            title=title,
            message=message,
            created_at=stamp,
            is_read=0,
        )

    def list_notifications(self, limit: int = 25, unread_only: bool = False) -> List[NotificationRecord]:
        query = "SELECT * FROM notifications"
        if unread_only:
            query += " WHERE is_read = 0"
        query += " ORDER BY id DESC LIMIT ?"
        with self._connect() as conn:
            rows = conn.execute(query, (int(limit),)).fetchall()
        return [
            NotificationRecord(
                id=int(r["id"]),
                task_id=int(r["task_id"]) if r["task_id"] is not None else None,
                kind=str(r["kind"]),
                title=str(r["title"]),
                message=str(r["message"]),
                created_at=str(r["created_at"]),
                is_read=int(r["is_read"] or 0),
            )
            for r in rows
        ]

    def mark_notifications_read(self) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE notifications SET is_read = 1 WHERE is_read = 0")

    def log_assistant_turn(
        self,
        source: str,
        user_text: str,
        intent: str,
        assistant_reply: str,
        provider: str,
    ) -> None:
        stamp = now_local().strftime(DATETIME_FMT)
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO assistant_logs (source, user_text, intent, assistant_reply, provider, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (source, user_text, intent, assistant_reply, provider, stamp),
            )

    def list_assistant_logs(self, limit: int = 30) -> List[Dict[str, str]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM assistant_logs ORDER BY id DESC LIMIT ?",
                (int(limit),),
            ).fetchall()
        return [dict(r) for r in reversed(rows)]

    def clear_assistant_logs(self) -> int:
        """Delete all saved chatbot conversation messages."""
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM assistant_logs")
            return int(cur.rowcount or 0)
