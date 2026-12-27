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


