"""Queflow main Streamlit entrypoint (`streamlit run app.py`) with backward-compatible helpers."""

from __future__ import annotations

from datetime import datetime
from typing import List, Tuple

from queflow.db import TaskRepository
from queflow.models import TaskItem, now_local
from queflow.ui.dashboard import render_queflow_app

_DEFAULT_REPO = TaskRepository()


def now() -> datetime:
    """Return current local datetime."""
    return now_local()


def get_task_status(task: Tuple[int, str, str, int] | TaskItem) -> str:
    """Evaluate Pending / Done / Expired status for a legacy task tuple or TaskItem."""
    if isinstance(task, TaskItem):
        return task.status_label()
    item = TaskItem(id=int(task[0]), task=str(task[1]), time=str(task[2]), done=int(task[3]))
    return item.status_label()


def add_task(name: str, task_time: str, priority: str = "medium", category: str = "general") -> TaskItem:
    """Add a task to SQLite tasks.db."""
    return _DEFAULT_REPO.add_task(name=name, task_time=task_time, priority=priority, category=category)


def get_tasks() -> List[Tuple[int, str, str, int]]:
    """Return all tasks as legacy (id, task, time, done) tuples sorted chronologically."""
    return [t.as_legacy_tuple() for t in _DEFAULT_REPO.list_tasks()]


def mark_done(task_id: int) -> None:
    """Mark a task as completed."""
    _DEFAULT_REPO.mark_done(task_id)


def delete_task(task_id: int) -> None:
    """Delete a task by ID."""
    _DEFAULT_REPO.delete_task(task_id)


if __name__ == "__main__":
    render_queflow_app()
