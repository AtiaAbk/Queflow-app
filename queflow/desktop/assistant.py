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

    def __init__(self, config: Optional[KiueeConfig] = None) -> None:
        self.config = config or load_config()
        self.repo = TaskRepository(self.config.db_path)
        self.speaker = VoiceSpeaker(
            enabled=self.config.tts_enabled,
            rate_wpm=self.config.tts_rate_wpm,
            voice_name=self.config.tts_voice,
        )
        self.notifier = DesktopNotifier(
            repo=self.repo,
            config=self.config,
            speaker=self.speaker,
        )
        self.agent = KiueeAgent(repo=self.repo, config=self.config)
        self.daemon = ReminderDaemon(
            repo=self.repo,
            config=self.config,
            notifier=self.notifier,
        )
        self.listener = DesktopVoiceListener(language=self.config.stt_language)
        self._stop_flag = False
        self._awake_until: float = 0.0

    def execute_once(self, command: str, speak: bool = True) -> str:
        """Execute a single command string via Kiuee and optionally speak the response."""
        decision = self.agent.handle_command(command, source="desktop_cli", require_wake_word=False)
        reply = decision.reply if decision else "No command provided."
        if speak and self.config.tts_enabled:
            self.speaker.speak(reply, block=True)
        return reply

    def _on_voice_utterance(self, transcript: str) -> None:
        now_ts = time.time()
        wake_hit, remainder = strip_wake_word(transcript)

        # Accept utterance either if 'Hey Kiuee' was spoken OR within 12s active conversation window
        if not wake_hit and now_ts > self._awake_until:
            return

        print(f"\n🎙️  Heard: {transcript}")
        if wake_hit and not remainder:
            self._awake_until = now_ts + 15.0
            ack = "Yes! Kiuee is listening. What would you like to do?"
            print(f"🤖 Kiuee: {ack}")
            self.notifier.send_os_banner("🎙️ Kiuee Awake", "Listening for your task command...")
            self.speaker.speak(ack, block=False)
            return

        # Execute command
        self._awake_until = now_ts + 10.0
        target_cmd = transcript if wake_hit else f"Hey Kiuee {transcript}"
        decision = self.agent.handle_command(target_cmd, source="desktop_voice")
        if decision:
            print(f"🤖 Kiuee [{decision.intent}]: {decision.reply}\n> ", end="", flush=True)
            self.speaker.speak(decision.reply, block=False)

