"""Integration tests for KiueeAgent NLU + SQLite task add, complete, snooze, and delete commands."""

from datetime import datetime
from pathlib import Path

from queflow.agent.orchestrator import KiueeAgent
from queflow.config import KiueeConfig
from queflow.db import TaskRepository


REF = datetime(2026, 12, 28, 12, 0, 0)


def _make_agent(tmp_path: Path) -> tuple[KiueeAgent, TaskRepository]:
    db_file = str(tmp_path / "test_tasks.db")
    cfg = KiueeConfig(db_path=db_file, llm_provider="nlu", tts_enabled=False, notifications_enabled=False)
    repo = TaskRepository(db_file)
    return KiueeAgent(repo=repo, config=cfg), repo


