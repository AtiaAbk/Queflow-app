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

