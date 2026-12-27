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

    def _execute_decision(self, decision: AgentDecision, ref: datetime) -> AgentDecision:
        intent = decision.intent

        if intent in ("wake_ack", "greeting", "help"):
            return decision

        if intent == "add_task":
            title = (decision.task_name or "").strip() or "New Task"
            dt: datetime
            if decision.scheduled_time:
                try:
                    dt = parse_db_time(decision.scheduled_time)
                except ValueError:
                    dt, _, _ = extract_natural_datetime(decision.scheduled_time, reference=ref)
            else:
                dt = ref + timedelta(hours=1)

            # Ensure future deadline if slightly behind due to rounding
            if dt < ref - timedelta(minutes=1):
                dt = ref + timedelta(hours=1)

            created = self.repo.add_task(
                name=title,
                task_time=dt,
                priority=decision.priority,
                category=decision.category,
                notes=decision.notes,
                reminder_minutes=decision.reminder_minutes or self.config.default_reminder_minutes,
            )
            decision.task_id = created.id
            decision.scheduled_time = created.time
            decision.affected_tasks = [created.to_dict()]
            pretty_time = created.scheduled_dt.strftime("%b %d, %I:%M %p")
            decision.reply = (
                f"Done! Added '{created.task}' ({created.priority} priority, #{created.category}) "
                f"for {pretty_time}. I'll remind you {created.reminder_minutes} minutes before."
            )
            return decision

        if intent == "complete_task":
            target = self.repo.find_best_match(
                query=decision.target_query,
                task_id=decision.task_id,
                prefer_pending=True,
            )
            if not target:
                label = decision.target_query or (f"#{decision.task_id}" if decision.task_id else "that task")
                decision.reply = f"I couldn't find a matching task for '{label}'."
                return decision
            updated = self.repo.mark_done(target.id, done=True)
            if updated:
                decision.task_id = updated.id
                decision.affected_tasks = [updated.to_dict()]
                decision.reply = f"Awesome! Marked task #{updated.id} ('{updated.task}') as Done."
            return decision

        if intent == "delete_task":
            target = self.repo.find_best_match(
                query=decision.target_query,
                task_id=decision.task_id,
                prefer_pending=False,
            )
            if not target:
                label = decision.target_query or (f"#{decision.task_id}" if decision.task_id else "that task")
                decision.reply = f"I couldn't find any task matching '{label}' to delete."
                return decision
            removed = self.repo.delete_task(target.id)
            if removed:
                decision.task_id = removed.id
                decision.affected_tasks = [removed.to_dict()]
                decision.reply = f"Deleted task #{removed.id} ('{removed.task}') from Queflow."
            return decision

        if intent == "bulk_delete":
            scope = decision.bulk_scope or "done"
            count = self.repo.bulk_delete(scope, reference=ref)
            if count == 0:
                decision.reply = f"There are no {scope} tasks to clear right now."
            else:
                decision.reply = f"Cleaned up {count} {scope} task{'s' if count != 1 else ''}!"
            return decision

        if intent == "snooze_task":
            target = self.repo.find_best_match(
                query=decision.target_query,
                task_id=decision.task_id,
                prefer_pending=True,
            )
            if not target:
                 pending_list = self.repo.list_tasks(status="pending")
                 target = pending_list[0] if pending_list else None
            if not target:
                decision.reply = "No matching pending task found to snooze."
                return decision
            mins = decision.snooze_minutes or 15
            updated = self.repo.snooze_task(target.id, minutes=mins, reference=ref)
            if updated:
                decision.task_id = updated.id
                decision.affected_tasks = [updated.to_dict()]
                pretty_time = updated.scheduled_dt.strftime("%b %d, %I:%M %p")
                decision.reply = f"Snoozed '{updated.task}' by {mins} minutes (now due {pretty_time})."
            return decision

        if intent == "reschedule_task":
            target = self.repo.find_best_match(
                query=decision.target_query,
                task_id=decision.task_id,
                prefer_pending=True,
            )
            if not target or not decision.scheduled_time:
                decision.reply = "I couldn't find that task or parse the new schedule time."
                return decision
            updated = self.repo.update_task(target.id, task_time=decision.scheduled_time)
            if updated:
                decision.task_id = updated.id
                decision.affected_tasks = [updated.to_dict()]
                pretty_time = updated.scheduled_dt.strftime("%b %d, %I:%M %p")
                decision.reply = f"Rescheduled '{updated.task}' to {pretty_time}."
            return decision

        if intent == "list_tasks":
            status = decision.filter_status or "pending"
            items = self.repo.list_tasks(status=status, reference=ref)
            decision.affected_tasks = [t.to_dict() for t in items]
            if not items:
                label = "" if status == "all" else f" {status}"
                decision.reply = f"You have no{label} tasks right now. Everything looks clear!"
            else:
                preview = ", ".join(
                    f"#{t.id} {t.task} ({t.human_countdown(ref)})" for t in items[:5]
                )
                more = f" and {len(items) - 5} more" if len(items) > 5 else ""
                label = "scheduled" if status == "all" else status
                decision.reply = f"You have {len(items)} {label} task{'s' if len(items) != 1 else ''}: {preview}{more}."
            return decision

        if intent == "summary":
            metrics = self.repo.get_metrics(ref)
            decision.reply = (
                f"Queflow Briefing: {metrics['total']} total tasks — "
                f"{metrics['pending']} pending ({metrics['due_soon']} due within 30 mins), "
                f"{metrics['done']} completed ({metrics['completion_rate']}%), and "
                f"{metrics['expired']} expired."
            )
            return decision

        if intent == "test_reminder":
            metrics = self.repo.get_metrics(ref)
            decision.reply = (
                f"Reminder check complete! You currently have {metrics['pending']} pending task(s) "
                f"and {metrics['due_soon']} due within the next 30 minutes."
            )
            return decision

        if decision.reply:
            return decision

        decision.reply = (
            "I heard you, but wasn't sure which task action to run. "
            "Try saying: 'Hey Kiuee, add lab report tomorrow at 5pm', "
            "'Mark homework done', 'Delete assignment', or 'What tasks are pending?'"
        )
        return decision
