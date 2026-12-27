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


@dataclass
class KiueeConfig:
    """Runtime configuration for Kiuee AI, voice engine, and reminder daemon."""

    db_path: str = field(default_factory=lambda: os.getenv("QUEFLOW_DB_PATH", str(DEFAULT_DB_PATH)))
    assistant_name: str = "Kiuee"
    wake_phrase: str = "Hey Kiuee"

    # LLM settings (auto-detects local Ollama first, falls back to Gemini/OpenAI or built-in NLU)
    llm_provider: str = field(default_factory=lambda: os.getenv("KIUEE_LLM_PROVIDER", "auto"))
    ollama_base_url: str = field(
        default_factory=lambda: os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    )
    ollama_model: str = field(default_factory=lambda: os.getenv("OLLAMA_MODEL", "qwen3.5:2b"))
    gemini_api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY", ""))
    gemini_model: str = field(default_factory=lambda: os.getenv("GEMINI_MODEL", "gemini-2.5-flash"))
    openai_api_key: str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    openai_base_url: str = field(
        default_factory=lambda: os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    )
    openai_model: str = field(default_factory=lambda: os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
    llm_timeout_seconds: float = float(os.getenv("KIUEE_LLM_TIMEOUT", "15.0"))

    # Voice settings
    tts_enabled: bool = field(
        default_factory=lambda: os.getenv("KIUEE_TTS_ENABLED", "true").lower() in ("1", "true", "yes")
    )
    tts_rate_wpm: int = int(os.getenv("KIUEE_TTS_RATE", "185"))
    tts_voice: str = field(default_factory=lambda: os.getenv("KIUEE_TTS_VOICE", "Samantha"))
    stt_language: str = field(default_factory=lambda: os.getenv("KIUEE_STT_LANG", "en-US"))

    # Reminder & Notification settings
    notifications_enabled: bool = field(
        default_factory=lambda: os.getenv("KIUEE_NOTIFICATIONS_ENABLED", "true").lower()
        in ("1", "true", "yes")
    )
    voice_reminders_enabled: bool = field(
        default_factory=lambda: os.getenv("KIUEE_VOICE_REMINDERS", "true").lower()
        in ("1", "true", "yes")
    )
    default_reminder_minutes: int = int(os.getenv("KIUEE_DEFAULT_REMINDER_MIN", "15"))
    urgent_reminder_minutes: int = int(os.getenv("KIUEE_URGENT_REMINDER_MIN", "2"))
    daemon_poll_seconds: int = int(os.getenv("KIUEE_POLL_SECONDS", "20"))
    pending_digest_minutes: int = int(os.getenv("KIUEE_PENDING_DIGEST_MIN", "30"))


def load_config(db_path: str | None = None) -> KiueeConfig:
    """Load Kiuee configuration with optional DB path override."""
    cfg = KiueeConfig()
    if db_path:
        cfg.db_path = db_path
    return cfg
