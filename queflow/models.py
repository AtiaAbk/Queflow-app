"""Domain models and serialization helpers for Queflow tasks, reminders, and Kiuee actions."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


DATETIME_FMT = "%Y-%m-%d %H:%M:%S"


def now_local() -> datetime:
    """Return the current local system datetime."""
    return datetime.now()


