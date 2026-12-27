"""Kiuee AI Orchestrator — routes voice & text commands through NLU + LLM and executes DB tools."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from queflow.agent.llm_client import KiueeLLMClient
from queflow.agent.nlu import parse_command_nlu
from queflow.agent.time_parser import extract_natural_datetime
from queflow.config import KiueeConfig, load_config
from queflow.db import TaskRepository
from queflow.models import DATETIME_FMT, AgentDecision, now_local, parse_db_time
from queflow.voice.wake_word import strip_wake_word


class KiueeAgent:
    """High-level conversational & action-taking AI agent for Queflow."""

    def __init__(
        self,
        repo: Optional[TaskRepository] = None,
        config: Optional[KiueeConfig] = None,
    ) -> None:
        self.config = config or load_config()
        self.repo = repo or TaskRepository(self.config.db_path)
        self.llm = KiueeLLMClient(self.config)

