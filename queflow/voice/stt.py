"""Microphone Speech-to-Text (STT) listener for the Kiuee Desktop Assistant."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional


@dataclass
class TranscriptResult:
    ok: bool
    text: str = ""
    error: str = ""


class DesktopVoiceListener:
    """Captures microphone audio and transcribes speech for 'Hey Kiuee' desktop mode."""

    def __init__(
        self,
        language: str = "en-US",
        phrase_time_limit: int = 9,
        pause_threshold: float = 0.8,
    ) -> None:
        self.language = language
        self.phrase_time_limit = phrase_time_limit
        self.pause_threshold = pause_threshold
        self._sr = None
        self._recognizer = None
        self._load_backend()

