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


def main() -> int:
    args = build_parser().parse_args()
    cfg = load_config(db_path=args.db)
    if args.provider:
        cfg.llm_provider = args.provider
    if args.no_tts:
        cfg.tts_enabled = False
        cfg.voice_reminders_enabled = False

    assistant = KiueeDesktopAssistant(config=cfg)

    if args.check_reminders:
        alerts = assistant.daemon.check_once(include_pending_digest=True, os_alert=True)
        print(f"Kiuee reminder scan complete: {len(alerts)} notification(s) dispatched.")
        for rec in alerts:
            print(f"  • [{rec.kind}] {rec.title} — {rec.message}")
        return 0

    if args.once:
        reply = assistant.execute_once(args.once, speak=not args.no_tts)
        print(f"🤖 Kiuee: {reply}")
        return 0

    if args.hud:
        assistant.run_hud()
        return 0

    assistant.run(
        enable_voice=not args.text_only,
        enable_repl=not args.daemon,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
