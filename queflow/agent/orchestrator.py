"""Kiuee AI Orchestrator — exact, human-tone execution of voice & text commands."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from queflow.agent.llm_client import KiueeLLMClient
from queflow.agent.nlu import parse_command_nlu
from queflow.agent.time_parser import extract_natural_datetime
from queflow.config import KiueeConfig, load_config
from queflow.db import TaskRepository
from queflow.models import AgentDecision, now_local, parse_db_time
from queflow.voice.wake_word import strip_wake_word


def _human_time(dt: datetime, ref: datetime) -> str:
    """Format timestamp naturally ('today at 5:00 PM', 'tomorrow at 9:00 AM', 'Dec 30 at 2:30 PM')."""
    clock = dt.strftime("%I:%M %p").lstrip("0")
    delta_days = (dt.date() - ref.date()).days
    if delta_days == 0:
        return f"today at {clock}"
    if delta_days == 1:
        return f"tomorrow at {clock}"
    return f"{dt.strftime('%b %d')} at {clock}"


class KiueeAgent:
    """High-level conversational & task-executing agent for Queflow."""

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
        """Process a voice or text message, perform exact task action if requested, and reply concisely."""
        if not text or not text.strip():
            return None

        ref = reference or now_local()
        wake_hit, stripped = strip_wake_word(text)
        if require_wake_word and not wake_hit:
            return None

        decision = parse_command_nlu(
            raw_text=text,
            reference=ref,
            default_reminder_minutes=self.config.default_reminder_minutes,
        )

        # If not a clear deterministic command, ask configured LLM with recent chat history
        if decision.intent == "unknown":
            tasks = self.repo.list_tasks(reference=ref)
            history = self.repo.list_assistant_logs(limit=4)
            llm_decision = self.llm.interpret(
                stripped or text,
                tasks,
                reference=ref,
                history=history,
            )
            if llm_decision is not None:
                llm_decision.wake_triggered = wake_hit
                decision = llm_decision

        executed = self._execute_decision(decision, ref=ref)

        if executed.intent != "clear_chat":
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

        if intent == "clear_chat":
            self.repo.clear_assistant_logs()
            decision.reply = "Chat cleared."
            return decision

        if intent == "add_task":
            title = (decision.task_name or "").strip() or "New Task"
            if decision.scheduled_time:
                try:
                    dt = parse_db_time(decision.scheduled_time)
                except ValueError:
                    dt, _, _ = extract_natural_datetime(decision.scheduled_time, reference=ref)
            else:
                dt = ref + timedelta(hours=1)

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
            when = _human_time(created.scheduled_dt, ref)
            prio_note = f" ({created.priority})" if created.priority in ("high", "urgent") else ""
            decision.reply = f"Added '{created.task}'{prio_note} for {when}."
            return decision

        if intent == "complete_task":
            target = self.repo.find_best_match(
                query=decision.target_query,
                task_id=decision.task_id,
                prefer_pending=True,
            )
            if not target:
                label = decision.target_query or (f"#{decision.task_id}" if decision.task_id else "that task")
                decision.reply = f"Couldn't find '{label}'."
                return decision
            updated = self.repo.mark_done(target.id, done=True)
            if updated:
                decision.task_id = updated.id
                decision.affected_tasks = [updated.to_dict()]
                decision.reply = f"Marked '{updated.task}' as done."
            return decision

        if intent == "delete_task":
            target = self.repo.find_best_match(
                query=decision.target_query,
                task_id=decision.task_id,
                prefer_pending=False,
            )
            if not target:
                label = decision.target_query or (f"#{decision.task_id}" if decision.task_id else "that task")
                decision.reply = f"Couldn't find '{label}'."
                return decision
            removed = self.repo.delete_task(target.id)
            if removed:
                decision.task_id = removed.id
                decision.affected_tasks = [removed.to_dict()]
                decision.reply = f"Deleted '{removed.task}'."
            return decision

        if intent == "bulk_delete":
            scope = decision.bulk_scope or "done"
            count = self.repo.bulk_delete(scope, reference=ref)
            if count == 0:
                decision.reply = f"No {scope} tasks to clear."
            else:
                decision.reply = f"Cleared {count} {scope} task{'s' if count != 1 else ''}."
            return decision

        if intent == "snooze_task":
            target = self.repo.find_best_match(
                query=decision.target_query,
                task_id=decision.task_id,
                prefer_pending=True,
            )
            if not target:
                pending_list = self.repo.list_tasks(status="pending", reference=ref)
                target = pending_list[0] if pending_list else None
            if not target:
                decision.reply = "No pending task to snooze."
                return decision
            mins = decision.snooze_minutes or 15
            updated = self.repo.snooze_task(target.id, minutes=mins, reference=ref)
            if updated:
                decision.task_id = updated.id
                decision.affected_tasks = [updated.to_dict()]
                decision.reply = f"Snoozed '{updated.task}' to {_human_time(updated.scheduled_dt, ref)}."
            return decision

        if intent == "reschedule_task":
            target = self.repo.find_best_match(
                query=decision.target_query,
                task_id=decision.task_id,
                prefer_pending=True,
            )
            if not target or not decision.scheduled_time:
                decision.reply = "Couldn't find that task or time."
                return decision
            updated = self.repo.update_task(target.id, task_time=decision.scheduled_time)
            if updated:
                decision.task_id = updated.id
                decision.affected_tasks = [updated.to_dict()]
                decision.reply = f"Moved '{updated.task}' to {_human_time(updated.scheduled_dt, ref)}."
            return decision

        if intent == "list_tasks":
            status = decision.filter_status or "pending"
            items = self.repo.list_tasks(status=status, reference=ref)
            decision.affected_tasks = [t.to_dict() for t in items]
            label = "task" if status == "all" else f"{status} task"
            if not items:
                decision.reply = "No tasks right now." if status == "all" else f"No {status} tasks."
            else:
                preview = ", ".join(
                    f"{t.task} ({t.human_countdown(ref)})" for t in items[:5]
                )
                more = f" +{len(items) - 5} more" if len(items) > 5 else ""
                plural = "s" if len(items) != 1 else ""
                decision.reply = f"{len(items)} {label}{plural}: {preview}{more}."
            return decision

        if intent == "summary":
            m = self.repo.get_metrics(ref)
            decision.reply = f"{m['pending']} pending, {m['done']} done, {m['expired']} overdue."
            return decision

        if intent == "test_reminder":
            m = self.repo.get_metrics(ref)
            decision.reply = f"Reminder sent ({m['pending']} pending)."
            return decision

        if decision.reply:
            return decision

        decision.reply = "Didn't catch that — could you say it another way?"
        return decision
