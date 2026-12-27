"""Cross-platform Text-to-Speech (TTS) engine for Kiuee (macOS `say`, pyttsx3, Linux spd-say)."""

from __future__ import annotations

import platform
import queue
import re
import shutil
import subprocess
import threading
from typing import Optional


def sanitize_for_speech(text: str) -> str:
    """Remove markdown symbols and emoji glyphs for natural spoken output."""
    cleaned = re.sub(r"[*_`~#>]+", " ", text)
    # Strip common emoji unicode blocks
    cleaned = re.sub(
        r"[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F✔️✅❌⏳📌📊📈➕🗑🔔⚡🟢🔴]+",
        " ",
        cleaned,
    )
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


class VoiceSpeaker:
    """Asynchronous non-blocking speech synthesizer for Kiuee."""

