"""Domain models and serialization helpers for Queflow tasks, reminders, and Kiuee actions."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


DATETIME_FMT = "%Y-%m-%d %H:%M:%S"


def now_local() -> datetime:
    """Return the current local system datetime."""
    return datetime.now()


def parse_db_time(time_str: str) -> datetime:
    """Parse stored SQLite task timestamp with graceful format handling."""
    for fmt in (DATETIME_FMT, "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %I:%M %p"):
        try:
            return datetime.strptime(time_str.strip(), fmt)
        except ValueError:
            continue
    raise ValueError(f"Unsupported task datetime string: {time_str!r}")


@dataclass
class TaskItem:
    """Represents a scheduled task in Queflow."""

    id: int
    task: str
    time: str
    done: int = 0
    priority: str = "medium"
    category: str = "general"
    notes: str = ""
    reminder_minutes: int = 15
    reminded_stage: str = ""
    created_at: str = ""
    updated_at: str = ""

    @property
    def scheduled_dt(self) -> datetime:
        return parse_db_time(self.time)

    @property
    def is_done(self) -> bool:
        return bool(self.done)

    def is_expired(self, reference: Optional[datetime] = None) -> bool:
        ref = reference or now_local()
        return (not self.is_done) and (self.scheduled_dt < ref)

    def is_pending(self, reference: Optional[datetime] = None) -> bool:
        ref = reference or now_local()
        return (not self.is_done) and (self.scheduled_dt >= ref)

    def minutes_remaining(self, reference: Optional[datetime] = None) -> float:
        ref = reference or now_local()
        return (self.scheduled_dt - ref).total_seconds() / 60.0

    def status_key(self, reference: Optional[datetime] = None) -> str:
        if self.is_done:
            return "done"
        if self.is_expired(reference):
            return "expired"
        return "pending"

    def status_label(self, reference: Optional[datetime] = None) -> str:
        key = self.status_key(reference)
        if key == "done":
            return "✔️ Done"
        if key == "expired":
            return "❌ Expired"
        return "⏳ Pending"

    def human_countdown(self, reference: Optional[datetime] = None) -> str:
        """Return human-friendly relative time remaining or overdue duration."""
        if self.is_done:
            return "Completed"
        mins = self.minutes_remaining(reference)
        abs_mins = int(round(abs(mins)))
        if abs_mins < 1:
            return "Due right now" if mins >= 0 else "Just expired"
        if abs_mins < 60:
            unit = f"{abs_mins}m"
        elif abs_mins < 1440:
            h, m = divmod(abs_mins, 60)
            unit = f"{h}h {m}m" if m else f"{h}h"
        else:
            d, rem = divmod(abs_mins, 1440)
            h = rem // 60
            unit = f"{d}d {h}h" if h else f"{d}d"
        return f"Due in {unit}" if mins >= 0 else f"Overdue by {unit}"

    def as_legacy_tuple(self) -> tuple[int, str, str, int]:
        """Backward-compatible tuple (id, task, time, done) used by original Queflow."""
        return (self.id, self.task, self.time, int(self.done))

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["status"] = self.status_key()
        data["status_label"] = self.status_label()
        data["countdown"] = self.human_countdown()
        return data


@dataclass
class NotificationRecord:
    """Represents a desktop/in-app notification emitted by Kiuee."""

    id: int
    task_id: Optional[int]
    kind: str
    title: str
    message: str
    created_at: str
    is_read: int = 0


@dataclass
class AgentDecision:
    """Structured command intent and parameters resolved by Kiuee."""

    intent: str
    reply: str = ""
    task_id: Optional[int] = None
    task_name: Optional[str] = None
    target_query: Optional[str] = None
    scheduled_time: Optional[str] = None
    priority: str = "medium"
    category: str = "general"
    notes: str = ""
    reminder_minutes: int = 15
    snooze_minutes: Optional[int] = None
    filter_status: Optional[str] = None
    bulk_scope: Optional[str] = None
    provider: str = "nlu"
    confidence: float = 1.0
    wake_triggered: bool = False
    raw_input: str = ""
    affected_tasks: List[Dict[str, Any]] = field(default_factory=list)
