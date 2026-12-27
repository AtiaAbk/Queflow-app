"""Central configuration and environment settings for Queflow and the Kiuee AI Assistant."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Tuple


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "tasks.db"

PRIORITIES: Tuple[str, ...] = ("low", "medium", "high", "urgent")
CATEGORIES: Tuple[str, ...] = ("general", "study", "work", "personal", "health", "finance")

WAKE_WORD_ALIASES: Tuple[str, ...] = (
    "hey kiuee",
    "hi kiuee",
    "hello kiuee",
    "ok kiuee",
    "okay kiuee",
    "oi kiuee",
    "kiuee",
    "hey queue",
    "hey cue",
    "hey quee",
    "hey kiui",
    "hey kiwi",
    "hey q",
    "hey cueflow",
    "hey queflow",
    "cueflow assistant",
    "queflow assistant",
)


