"""Deterministic NLU intent & entity parser for Kiuee (English + Banglish commands)."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Optional

from queflow.agent.time_parser import extract_natural_datetime
from queflow.models import DATETIME_FMT, AgentDecision, now_local
from queflow.voice.wake_word import strip_wake_word


PRIORITY_KEYWORDS = {
    "urgent": ("urgent", "critical", "asap", "emergency", "khub joruri", "joruri"),
    "high": ("high priority", "high", "important", "priority high", "important task"),
    "low": ("low priority", "low", "optional", "someday", "later priority"),
}

CATEGORY_KEYWORDS = {
    "study": ("assignment", "lab", "labreport", "exam", "quiz", "homework", "lecture", "thesis", "study", "class", "report", "presentation"),
    "work": ("meeting", "deploy", "client", "project", "standup", "email", "review", "sprint", "office", "deadline"),
    "health": ("workout", "gym", "doctor", "medicine", "walk", "sleep", "water", "run", "health"),
    "finance": ("bill", "pay", "payment", "invoice", "bank", "rent", "budget", "tax"),
    "personal": ("call", "buy", "grocery", "groceries", "family", "clean", "shop", "shopping", "friend"),
}


