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

    def __init__(
        self,
        repo: Optional[TaskRepository] = None,
        config: Optional[KiueeConfig] = None,
        notifier: Optional[DesktopNotifier] = None,
    ) -> None:
        self.config = config or load_config()
        self.repo = repo or TaskRepository(self.config.db_path)
        self.notifier = notifier or DesktopNotifier(repo=self.repo, config=self.config)
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._last_digest_at: Optional[datetime] = None

    def check_once(
        self,
        reference: Optional[datetime] = None,
        include_pending_digest: bool = True,
        os_alert: bool = True,
    ) -> List[NotificationRecord]:
        """Scan SQLite tasks once and emit any due reminders or pending task digests."""
        ref = reference or now_local()
        tasks = self.repo.list_tasks()
        emitted: List[NotificationRecord] = []
        pending_tasks: List[TaskItem] = []

        for task in tasks:
            if task.is_done:
                continue

            mins_left = task.minutes_remaining(ref)
            current_rank = STAGE_RANK.get(task.reminded_stage, 0)

            # 1. Newly expired task alert (only for tasks expiring within the last 60 mins so old historic rows don't flood)
            if mins_left < 0:
                if current_rank < STAGE_RANK["expired"] and mins_left >= -60:
                    rec = self.notifier.notify(
                        title=f"⏰ Deadline Reached: {task.task}",
                        message=f"Task #{task.id} '{task.task}' just passed its deadline ({task.time}).",
                        kind="expired_alert",
                        task_id=task.id,
                        speak_text=f"Hey! Kiuee reminder: your task {task.task} has reached its deadline.",
                        os_alert=os_alert,
                    )
                    emitted.append(rec)
                if current_rank < STAGE_RANK["expired"]:
                    self.repo.set_reminded_stage(task.id, "expired")
                continue

            pending_tasks.append(task)

            # 2. Urgent final-call reminder (<= urgent_reminder_minutes, default 2 min)
            if mins_left <= self.config.urgent_reminder_minutes and current_rank < STAGE_RANK["imminent"]:
                mins_disp = max(1, int(round(mins_left)))
                rec = self.notifier.notify(
                    title=f"🚨 Due in {mins_disp} min: {task.task}",
                    message=f"Urgent! '{task.task}' ({task.priority} priority) is due at {task.scheduled_dt.strftime('%I:%M %p')}.",
                    kind="imminent_reminder",
                    task_id=task.id,
                    speak_text=f"Urgent reminder from Kiuee! {task.task} is due in {mins_disp} minutes.",
                    os_alert=os_alert,
                )
                self.repo.set_reminded_stage(task.id, "imminent")
                emitted.append(rec)
                continue

            # 3. Standard lead-time reminder (<= task.reminder_minutes, default 15 min)
            lead_window = max(1, task.reminder_minutes or self.config.default_reminder_minutes)
            if mins_left <= lead_window and current_rank < STAGE_RANK["upcoming"]:
                mins_disp = max(1, int(round(mins_left)))
                rec = self.notifier.notify(
                    title=f"🔔 Upcoming Task: {task.task}",
                    message=f"Due in {mins_disp} min ({task.scheduled_dt.strftime('%I:%M %p')}) • Priority: {task.priority.upper()}",
                    kind="upcoming_reminder",
                    task_id=task.id,
                    speak_text=f"Reminder from Kiuee: {task.task} is coming up in {mins_disp} minutes.",
                    os_alert=os_alert,
                )
                self.repo.set_reminded_stage(task.id, "upcoming")
                emitted.append(rec)

        # 4. Periodic Pending-Task Digest Notification ("task pending takle notification dibe")
        if include_pending_digest and pending_tasks and not emitted:
            digest_due = (
                self._last_digest_at is None
                or (ref - self._last_digest_at) >= timedelta(minutes=max(1, self.config.pending_digest_minutes))
            )
            if digest_due:
                self._last_digest_at = ref
                next_task = pending_tasks[0]
                rec = self.notifier.notify(
                    title=f"📋 {len(pending_tasks)} Pending Task{'s' if len(pending_tasks) != 1 else ''} in Queflow",
                    message=f"Next due: '{next_task.task}' ({next_task.human_countdown(ref)}).",
                    kind="pending_digest",
                    task_id=next_task.id,
                    speak_text=(
                        f"Kiuee check-in: You have {len(pending_tasks)} pending "
                        f"{'task' if len(pending_tasks) == 1 else 'tasks'}. "
                        f"Next up is {next_task.task}, {next_task.human_countdown(ref)}."
                    ),
                    os_alert=os_alert,
                )
                emitted.append(rec)

        return emitted

    def start(self) -> None:
        """Start background polling thread if not already running."""
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True, name="KiueeReminderDaemon")
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()

    @property
    def is_running(self) -> bool:
        return bool(self._thread and self._thread.is_alive() and not self._stop_event.is_set())

    def _loop(self) -> None:
        poll = max(5, int(self.config.daemon_poll_seconds))
        while not self._stop_event.is_set():
            try:
                self.check_once(include_pending_digest=True, os_alert=True)
            except Exception:
                pass
            self._stop_event.wait(poll)


_SINGLETON_DAEMONS: Dict[str, ReminderDaemon] = {}
_SINGLETON_LOCK = threading.Lock()


def ensure_background_daemon(config: Optional[KiueeConfig] = None) -> ReminderDaemon:
    """Return a process-wide running ReminderDaemon for the target database path."""
    cfg = config or load_config()
    with _SINGLETON_LOCK:
        daemon = _SINGLETON_DAEMONS.get(cfg.db_path)
        if daemon is None:
            daemon = ReminderDaemon(config=cfg)
            _SINGLETON_DAEMONS[cfg.db_path] = daemon
        if not daemon.is_running:
            daemon.start()
        return daemon
