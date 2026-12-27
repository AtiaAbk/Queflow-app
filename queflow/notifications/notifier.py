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

