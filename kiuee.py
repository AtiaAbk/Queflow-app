#!/usr/bin/env python3
"""CLI entrypoint for the Kiuee Desktop & Voice Assistant (`python kiuee.py`)."""

from __future__ import annotations

import argparse

from queflow.config import load_config
from queflow.desktop.assistant import KiueeDesktopAssistant


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kiuee",
        description='Kiuee — AI Voice & Desktop Task Assistant for Queflow ("Hey Kiuee")',
    )
    parser.add_argument(
        "--db",
        default=None,
        help="Path to SQLite tasks.db (defaults to ./tasks.db)",
    )
    parser.add_argument(
        "--provider",
        choices=("auto", "ollama", "gemini", "openai", "nlu"),
        default=None,
        help="LLM reasoning provider (default: auto — uses local Ollama if available + Smart NLU)",
    )
    parser.add_argument(
        "--once",
        metavar="COMMAND",
        default=None,
        help='Run a single voice/text command and exit (e.g. --once "Hey Kiuee what tasks are pending?")',
    )
    parser.add_argument(
        "--daemon",
        action="store_true",
        help="Run headless background voice wake-word & pending-task reminder daemon",
    )
    parser.add_argument(
        "--text-only",
        action="store_true",
        help="Disable microphone capture and use interactive text console + TTS + desktop reminders",
    )
    parser.add_argument(
        "--no-tts",
        action="store_true",
        help="Mute spoken TTS responses",
    )
    parser.add_argument(
        "--check-reminders",
        action="store_true",
        help="Evaluate pending/upcoming tasks once, dispatch any desktop notifications, and exit",
    )
    parser.add_argument(
        "--hud",
        action="store_true",
        help="Open the floating always-on-top Kiuee Desktop Assistant HUD window",
    )
    return parser


