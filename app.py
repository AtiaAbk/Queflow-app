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


