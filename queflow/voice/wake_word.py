"""Wake-word detector for 'Hey Kiuee' with phonetic and fuzzy speech-to-text matching."""

from __future__ import annotations

import difflib
import re
from typing import Tuple

from queflow.config import WAKE_WORD_ALIASES


PHONETIC_TARGETS = (
    "kiuee",
    "kiui",
    "kiwi",
    "quee",
    "queue",
    "cue",
    "kyuee",
    "kewi",
    "kiwee",
    "queflow",
    "cueflow",
)

GREETING_PREFIXES = ("hey", "hi", "hello", "ok", "okay", "oi", "yo", "dear")


def detect_wake_word(text: str) -> bool:
    """Return True if utterance starts with or contains the 'Hey Kiuee' wake phrase."""
    hit, _ = strip_wake_word(text)
    return hit


