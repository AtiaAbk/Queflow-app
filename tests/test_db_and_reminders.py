"""Unit tests for legacy SQLite migration and proactive ReminderDaemon alerts."""

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from queflow.config import KiueeConfig
from queflow.db import TaskRepository
from queflow.notifications.notifier import DesktopNotifier
from queflow.notifications.scheduler import ReminderDaemon


def test_legacy_sqlite_migration_preserves_existing_rows(tmp_path: Path):
    db_file = tmp_path / "legacy.db"
    conn = sqlite3.connect(str(db_file))
    conn.execute("CREATE TABLE tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, task TEXT, time TEXT, done INTEGER)")
    conn.execute("INSERT INTO tasks (task, time, done) VALUES ('labreport', '2026-12-30 15:00:00', 0)")
    conn.commit()
    conn.close()

    repo = TaskRepository(db_file)
    items = repo.list_tasks()
    assert len(items) == 1
    assert items[0].task == "labreport"
    assert items[0].priority == "medium"
    assert items[0].category == "general"
    assert items[0].as_legacy_tuple() == (1, "labreport", "2026-12-30 15:00:00", 0)


