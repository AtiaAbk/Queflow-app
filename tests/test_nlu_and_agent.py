"""Integration tests for KiueeAgent NLU + SQLite task add, complete, snooze, and delete commands."""

from datetime import datetime
from pathlib import Path

from queflow.agent.orchestrator import KiueeAgent
from queflow.config import KiueeConfig
from queflow.db import TaskRepository


REF = datetime(2026, 12, 28, 12, 0, 0)


