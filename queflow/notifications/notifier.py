"""Cross-platform OS desktop notification & spoken reminder dispatcher for Kiuee."""

from __future__ import annotations

import platform
import shutil
import subprocess
from typing import Optional

from queflow.config import KiueeConfig, load_config
from queflow.db import TaskRepository
from queflow.models import NotificationRecord
from queflow.voice.tts import VoiceSpeaker


def _escape_applescript(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


class DesktopNotifier:
    """Sends native OS notifications (macOS, Linux, Windows), logs to SQLite, and speaks alerts."""

    def __init__(
        self,
        repo: Optional[TaskRepository] = None,
        config: Optional[KiueeConfig] = None,
        speaker: Optional[VoiceSpeaker] = None,
    ) -> None:
        self.config = config or load_config()
        self.repo = repo or TaskRepository(self.config.db_path)
        self.speaker = speaker or VoiceSpeaker(
            enabled=self.config.tts_enabled and self.config.voice_reminders_enabled,
            rate_wpm=self.config.tts_rate_wpm,
            voice_name=self.config.tts_voice,
        )
        self._system = platform.system().lower()
        self._osascript = shutil.which("osascript") if self._system == "darwin" else None
        self._notify_send = shutil.which("notify-send")

    def notify(
        self,
        title: str,
        message: str,
        kind: str = "reminder",
        task_id: Optional[int] = None,
        subtitle: str = "Kiuee AI • Queflow",
        speak_text: Optional[str] = None,
        os_alert: bool = True,
    ) -> NotificationRecord:
        """Persist notification in SQLite, trigger desktop banner, and optionally speak aloud."""
        record = self.repo.log_notification(
            kind=kind,
            title=title,
            message=message,
            task_id=task_id,
        )

        if os_alert and self.config.notifications_enabled:
            self.send_os_banner(title=title, message=message, subtitle=subtitle)

        if speak_text and self.config.voice_reminders_enabled and self.config.tts_enabled:
            self.speaker.speak(speak_text, block=False)

        return record

    def send_os_banner(
        self,
        title: str,
        message: str,
        subtitle: str = "Kiuee AI • Queflow",
    ) -> bool:
        """Dispatch a native OS desktop notification banner."""
        # 1. macOS Notification Center via osascript
        if self._osascript:
            t_esc = _escape_applescript(title)
            m_esc = _escape_applescript(message)
            s_esc = _escape_applescript(subtitle)
            script = (
                f'display notification "{m_esc}" '
                f'with title "{t_esc}" subtitle "{s_esc}" sound name "Glass"'
            )
            res = subprocess.run(
                [self._osascript, "-e", script],
                check=False,
                capture_output=True,
            )
            if res.returncode == 0:
                return True

        # 2. Linux libnotify via notify-send
        if self._notify_send:
            res = subprocess.run(
                [self._notify_send, f"{title} ({subtitle})", message],
                check=False,
                capture_output=True,
            )
            if res.returncode == 0:
                return True

        # 3. Optional plyer fallback (Windows / cross-platform)
        try:
            from plyer import notification as plyer_notif

            plyer_notif.notify(
                title=title,
                message=message,
                app_name="Queflow Kiuee",
                timeout=6,
            )
            return True
        except Exception:
            pass

        return False
