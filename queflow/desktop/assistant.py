"""Kiuee Desktop Assistant runtime: wake-word voice loop, interactive shell, and reminder daemon."""

from __future__ import annotations

import sys
import threading
import time
from typing import Optional

from queflow.agent.orchestrator import KiueeAgent
from queflow.config import KiueeConfig, load_config
from queflow.db import TaskRepository
from queflow.notifications.notifier import DesktopNotifier
from queflow.notifications.scheduler import ReminderDaemon
from queflow.voice.stt import DesktopVoiceListener
from queflow.voice.tts import VoiceSpeaker
from queflow.voice.wake_word import strip_wake_word


BANNER = r"""
╔══════════════════════════════════════════════════════════════════╗
║  ⚡ QUEFLOW AI  •  KIUEE DESKTOP & VOICE ASSISTANT v2.0          ║
║  Wake Phrase : "Hey Kiuee"                                       ║
║  Capabilities: Add • Done • Delete • Snooze • Pending Reminders  ║
╚══════════════════════════════════════════════════════════════════╝
"""


class KiueeDesktopAssistant:
    """Runs Kiuee on the user's desktop with voice wake-word detection, text shell, and OS alerts."""

