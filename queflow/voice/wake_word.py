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


def strip_wake_word(text: str) -> Tuple[bool, str]:
    """
    Check if text triggers 'Hey Kiuee' (exact, phonetic alias, or fuzzy match)
    and return (triggered, remaining_command_text).
    """
    if not text or not text.strip():
        return False, ""

    cleaned = text.strip()
    norm = re.sub(r"[^\w\s]", " ", cleaned.lower())
    norm = re.sub(r"\s+", " ", norm).strip()

    # 1. Exact alias prefix check (longest alias first)
    for alias in sorted(WAKE_WORD_ALIASES, key=len, reverse=True):
        pattern = rf"^\s*[,.\-!?\s]*{re.escape(alias)}\b[,:!\-?\s]*(.*)$"
        match = re.match(pattern, cleaned, flags=re.IGNORECASE)
        if match:
            return True, match.group(1).strip()

    # 2. Two-token fuzzy phonetic prefix check: e.g. "hey kyui ...", "hi kiwee ..."
    tokens = norm.split()
    if len(tokens) >= 2 and tokens[0] in GREETING_PREFIXES:
        second = tokens[1]
        if _is_phonetic_kiuee(second):
            # Strip first two words from original cleaned string
            m2 = re.match(r"^\s*\S+\s+\S+[,:!\-?\s]*(.*)$", cleaned)
            remainder = m2.group(1).strip() if m2 else ""
            return True, remainder

    # 3. Single-token fuzzy wake word at start: e.g. "kiwee add task..."
    if tokens and _is_strict_kiuee(tokens[0]):
        m1 = re.match(r"^\s*\S+[,:!\-?\s]*(.*)$", cleaned)
        remainder = m1.group(1).strip() if m1 else ""
        return True, remainder

    return False, cleaned


def _is_phonetic_kiuee(word: str) -> bool:
    w = word.lower().strip()
    if w in PHONETIC_TARGETS or w == "q":
        return True
    return any(difflib.SequenceMatcher(None, w, target).ratio() >= 0.74 for target in PHONETIC_TARGETS)


def _is_strict_kiuee(word: str) -> bool:
    w = word.lower().strip()
    strict_targets = ("kiuee", "kiui", "kiwee", "kyuee", "quee")
    if w in strict_targets:
        return True
    return any(difflib.SequenceMatcher(None, w, t).ratio() >= 0.82 for t in strict_targets)
