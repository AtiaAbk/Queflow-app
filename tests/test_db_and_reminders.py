"""Unit tests for legacy SQLite migration and proactive ReminderDaemon alerts."""

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from queflow.config import KiueeConfig
from queflow.db import TaskRepository
from queflow.notifications.notifier import DesktopNotifier
from queflow.notifications.scheduler import ReminderDaemon


