"""Background reminder scheduler monitoring pending, due-soon, and expired tasks."""

from __future__ import annotations

import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from queflow.config import KiueeConfig, load_config
from queflow.db import TaskRepository
from queflow.models import NotificationRecord, TaskItem, now_local
from queflow.notifications.notifier import DesktopNotifier


STAGE_RANK = {
    "": 0,
    "upcoming": 1,
    "imminent": 2,
    "expired": 3,
}


class ReminderDaemon:
    """Evaluates task deadlines and dispatches desktop + spoken reminders via Kiuee."""

