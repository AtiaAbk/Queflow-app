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

