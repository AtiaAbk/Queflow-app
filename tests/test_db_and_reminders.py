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


def test_reminder_daemon_emits_upcoming_imminent_expired_and_digest(tmp_path: Path):
    db_file = str(tmp_path / "reminders.db")
    cfg = KiueeConfig(
        db_path=db_file,
        notifications_enabled=False,
        tts_enabled=False,
        voice_reminders_enabled=False,
        default_reminder_minutes=15,
        urgent_reminder_minutes=2,
        pending_digest_minutes=30,
    )
    repo = TaskRepository(db_file)
    notifier = DesktopNotifier(repo=repo, config=cfg)
    daemon = ReminderDaemon(repo=repo, config=cfg, notifier=notifier)

    ref = datetime(2026, 12, 28, 14, 0, 0)
    task = repo.add_task("System Design Viva", ref + timedelta(minutes=60), reminder_minutes=15)

    # 1. 60 mins out -> triggers initial Pending Digest notification
    alerts_digest = daemon.check_once(reference=ref, include_pending_digest=True, os_alert=False)
    assert len(alerts_digest) == 1
    assert alerts_digest[0].kind == "pending_digest"

    # 2. 12 mins before deadline -> triggers Upcoming Task Reminder
    alerts_upcoming = daemon.check_once(
        reference=ref + timedelta(minutes=48),
        include_pending_digest=False,
        os_alert=False,
    )
    assert len(alerts_upcoming) == 1
    assert alerts_upcoming[0].kind == "upcoming_reminder"
    assert repo.get_task_by_id(task.id).reminded_stage == "upcoming"

    # 3. 1 min before deadline -> triggers Urgent Imminent Reminder
    alerts_imminent = daemon.check_once(
        reference=ref + timedelta(minutes=59),
        include_pending_digest=False,
        os_alert=False,
    )
    assert len(alerts_imminent) == 1
    assert alerts_imminent[0].kind == "imminent_reminder"
    assert repo.get_task_by_id(task.id).reminded_stage == "imminent"

    # 4. 2 mins past deadline -> triggers Expired Alert once
    alerts_expired = daemon.check_once(
        reference=ref + timedelta(minutes=62),
        include_pending_digest=False,
        os_alert=False,
    )
    assert len(alerts_expired) == 1
    assert alerts_expired[0].kind == "expired_alert"
    assert repo.get_task_by_id(task.id).reminded_stage == "expired"

    # 5. Re-checking does not spam duplicate expired alerts
    alerts_dup = daemon.check_once(
        reference=ref + timedelta(minutes=65),
        include_pending_digest=False,
        os_alert=False,
    )
    assert len(alerts_dup) == 0
