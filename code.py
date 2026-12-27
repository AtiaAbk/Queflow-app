"""Queflow interactive CLI edition (`python code.py`) backed by SQLite & Kiuee AI commands."""

from __future__ import annotations

import os
import time
from datetime import datetime
from typing import Optional

from queflow.agent.orchestrator import KiueeAgent
from queflow.config import load_config
from queflow.db import TaskRepository
from queflow.models import DATETIME_FMT, now_local
from queflow.notifications.scheduler import ReminderDaemon


def get_current_time() -> datetime:
    return now_local()


def parse_datetime(date_str: str, time_str: str) -> Optional[datetime]:
    formats = (
        "%Y-%m-%d %H:%M",
        "%d/%m/%Y %H:%M",
        "%Y-%m-%d %I:%M %p",
        "%d/%m/%Y %I:%M %p",
    )
    combined = f"{date_str.strip()} {time_str.strip()}"
    for fmt in formats:
        try:
            return datetime.strptime(combined, fmt)
        except ValueError:
            continue
    return None


