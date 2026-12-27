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

    def handle_command(
        self,
        text: str,
        source: str = "text",
        require_wake_word: bool = False,
        reference: Optional[datetime] = None,
    ) -> Optional[AgentDecision]:
        """
        Process a voice or text utterance, execute any matching task mutation,
        record conversation history, and return Kiuee's structured response.
        """
        if not text or not text.strip():
            return None

        ref = reference or now_local()
        wake_hit, stripped = strip_wake_word(text)
        if require_wake_word and not wake_hit:
            return None

        # Step 1: Fast deterministic NLU parse
        decision = parse_command_nlu(
            raw_text=text,
            reference=ref,
            default_reminder_minutes=self.config.default_reminder_minutes,
        )

        # Step 2: If NLU is uncertain ("unknown"), escalate to configured LLM (local Ollama / Gemini / OpenAI)
        if decision.intent == "unknown":
            tasks = self.repo.list_tasks()
            llm_decision = self.llm.interpret(stripped or text, tasks, reference=ref)
            if llm_decision is not None:
                llm_decision.wake_triggered = wake_hit
                decision = llm_decision

        # Step 3: Execute action against SQLite TaskRepository
        executed = self._execute_decision(decision, ref=ref)

        # Step 4: Persist assistant turn
        self.repo.log_assistant_turn(
            source=source,
            user_text=text.strip(),
            intent=executed.intent,
            assistant_reply=executed.reply,
            provider=executed.provider,
        )
        return executed

