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
    "study": (
        "assignment",
        "lab",
        "labreport",
        "exam",
        "quiz",
        "homework",
        "lecture",
        "thesis",
        "study",
        "class",
        "report",
        "presentation",
    ),
    "work": ("meeting", "deploy", "client", "project", "standup", "email", "review", "sprint", "office", "deadline"),
    "health": ("workout", "gym", "doctor", "medicine", "walk", "sleep", "water", "run", "health"),
    "finance": ("bill", "pay", "payment", "invoice", "bank", "rent", "budget", "tax"),
    "personal": ("call", "buy", "grocery", "groceries", "family", "clean", "shop", "shopping", "friend"),
}

QUESTION_START_RE = re.compile(
    r"^(?:what|whats|what's|who|where|when|why|how|is|are|was|were|can|could|would|should|do|does|did|tell\s+me\s+about|explain)\b",
    re.I,
)

TASK_WORD_RE = re.compile(
    r"\b(tasks?|todos?|to-dos?|pending|upcoming|due|overdue|expired|completed|done|finished|remaining|left|baki|schedule|list|queue|kaj|kormo|deadline|deadlines)\b",
    re.I,
)


def parse_command_nlu(
    raw_text: str,
    reference: Optional[datetime] = None,
    default_reminder_minutes: int = 15,
) -> AgentDecision:
    """Resolve user voice or text command into an exact, concise AgentDecision."""
    ref = reference or now_local()
    wake_detected, stripped = strip_wake_word(raw_text)
    command = stripped.strip()

    if not command:
        return AgentDecision(
            intent="wake_ack",
            reply="Yeah, listening.",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    lower = command.lower().strip(" ?!.")

    # 1. Greetings & quick conversational checks (short, natural human tone)
    if re.fullmatch(r"(hi|hello|hey|yo|sup|helo|hii|hey there|hi there)", lower):
        return AgentDecision(
            intent="greeting",
            reply="Hey! How can I help?",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    if re.fullmatch(r"(assalamu alaikum|salam|salaam|as-salamu alaykum)", lower):
        return AgentDecision(
            intent="greeting",
            reply="Walaikum assalam! Ki korte hobe bolo?",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    if re.fullmatch(r"(how are you|how r u|how are you doing|whats up|what's up)", lower):
        return AgentDecision(
            intent="greeting",
            reply="Doing good! What do you need?",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    if re.fullmatch(r"(kemon acho|kemon aco|ki khobor)", lower):
        return AgentDecision(
            intent="greeting",
            reply="Bhalo achi! Bolo, ki help korbo?",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    if re.fullmatch(r"(thanks|thank you|thx|ty|dhonnobad|shukriya)", lower):
        return AgentDecision(
            intent="greeting",
            reply="Anytime!",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    if re.fullmatch(r"(who are you|what is your name|what's your name)", lower):
        return AgentDecision(
            intent="greeting",
            reply="I'm Kiuee, your Queflow assistant.",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    if re.fullmatch(r"(tomar nam ki|tumi ke|tomar naam ki)", lower):
        return AgentDecision(
            intent="greeting",
            reply="Ami Kiuee, tomar Queflow assistant.",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    if re.fullmatch(r"(what time is it|current time|time now|tell me the time|what's the time)", lower):
        return AgentDecision(
            intent="greeting",
            reply=f"It's {ref.strftime('%I:%M %p').lstrip('0')}.",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    if re.fullmatch(r"(koyta baje|koto baje|ekhon koyta baje|time koto)", lower):
        return AgentDecision(
            intent="greeting",
            reply=f"Ekhon {ref.strftime('%I:%M %p').lstrip('0')} baje.",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    if re.fullmatch(r"(help|commands|what can you do|ki ki korte paro)", lower):
        return AgentDecision(
            intent="help",
            reply="I can add, finish, snooze, reschedule, delete, or list your tasks — just ask naturally.",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    # Clear chat history command
    if re.fullmatch(r"(clear|reset|delete)\s+(the\s+)?(chat|history|messages|conversation)", lower):
        return AgentDecision(
            intent="clear_chat",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    # 2. Bulk Delete ("clear all expired tasks", "delete completed tasks")
    bulk_del = re.search(
        r"\b(?:delete|remove|clear|clean|purge|muche\s*felo)\s+(?:all\s+)?(expired|overdue|completed|done)\s*(?:tasks?)?\b",
        lower,
    )
    if bulk_del:
        scope = bulk_del.group(1)
        norm_scope = "expired" if scope in ("expired", "overdue") else "done"
        return AgentDecision(
            intent="bulk_delete",
            bulk_scope=norm_scope,
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    # 3. Delete / Remove Single Task (English & Banglish)
    del_en = re.match(
        r"^(?:please\s+)?(?:delete|remove|cancel|drop|erase|trash)\s+(?:the\s+)?(?:task\s+)?(?:#?(\d+)\b|(.+))$",
        command,
        flags=re.I,
    )
    if del_en:
        tid = int(del_en.group(1)) if del_en.group(1) else None
        query = _clean_task_target(del_en.group(2)) if del_en.group(2) else None
        return AgentDecision(
            intent="delete_task",
            task_id=tid,
            target_query=query,
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    del_bn = re.match(
        r"^(.+?)\s+(?:task\s*(?:ta|ti)?\s*)?(?:delete|remove|bad|cancel|muche)\s*(?:koro|kore\s*dao|dao|felo|din)?$",
        command,
        flags=re.I,
    )
    if del_bn and not re.search(r"\b(add|jog|set)\b", lower):
        target = _clean_task_target(del_bn.group(1))
        tid = int(target) if target.isdigit() else None
        return AgentDecision(
            intent="delete_task",
            task_id=tid,
            target_query=None if tid else target,
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    # 4. Complete / Mark Done (English & Banglish)
    done_patterns = (
        r"^(?:please\s+)?(?:mark|set)\s+(?:the\s+)?(?:task\s+)?(?:#?(\d+)\b|(.+?))\s+(?:as\s+)?(?:done|completed?|finished)$",
        r"^(?:please\s+)?(?:complete|finish|check\s*off|tick)\s+(?:the\s+)?(?:task\s+)?(?:#?(\d+)\b|(.+))$",
    )
    for pat in done_patterns:
        m = re.match(pat, command, flags=re.I)
        if m:
            tid = int(m.group(1)) if m.group(1) else None
            query = _clean_task_target(m.group(2)) if m.group(2) else None
            return AgentDecision(
                intent="complete_task",
                task_id=tid,
                target_query=query,
                wake_triggered=wake_detected,
                raw_input=raw_text,
            )

    done_bn = re.match(
        r"^(.+?)\s+(?:task\s*(?:ta|ti)?\s*)?(?:done|complete|sesh|finish)\s*(?:koro|kore\s*dao|hoye\s*geche|hoise)?$",
        command,
        flags=re.I,
    )
    if done_bn and not re.search(r"\b(show|list|dekhao|what|which|clear|delete|remove)\b", lower):
        target = _clean_task_target(done_bn.group(1))
        tid = int(target) if target.isdigit() else None
        return AgentDecision(
            intent="complete_task",
            task_id=tid,
            target_query=None if tid else target,
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    # 5. Snooze Task
    snooze_m = re.match(
        r"^(?:please\s+)?snooze\s+(?:task\s+)?(?:#?(\d+)\b|(.+?))(?:(?:\s+by|\s+for)\s+(\d+)\s*(?:minutes?|mins?|m|hours?|hrs?|h))?$",
        command,
        flags=re.I,
    )
    if snooze_m:
        tid = int(snooze_m.group(1)) if snooze_m.group(1) else None
        query = _clean_task_target(snooze_m.group(2)) if snooze_m.group(2) else None
        mins = int(snooze_m.group(3)) if snooze_m.group(3) else 15
        if re.search(r"\b(hours?|hrs?)\b", lower) and snooze_m.group(3):
            mins *= 60
        return AgentDecision(
            intent="snooze_task",
            task_id=tid,
            target_query=query,
            snooze_minutes=mins,
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    # 6. Reschedule / Move Task
    resched_m = re.match(
        r"^(?:please\s+)?(?:reschedule|postpone|move|shift|update\s+time\s+of)\s+(?:task\s+)?(?:#?(\d+)\b|(.+?))\s+(?:to|for|at)\s+(.+)$",
        command,
        flags=re.I,
    )
    if resched_m:
        tid = int(resched_m.group(1)) if resched_m.group(1) else None
        query = _clean_task_target(resched_m.group(2)) if resched_m.group(2) else None
        dt, _, _ = extract_natural_datetime(resched_m.group(3), reference=ref)
        return AgentDecision(
            intent="reschedule_task",
            task_id=tid,
            target_query=query,
            scheduled_time=dt.strftime(DATETIME_FMT),
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    # 7. Summary / Overview
    if re.search(
        r"\b(briefing|summary|overview|stats|statistics|koyta\s+task|task\s+status)\b",
        lower,
    ) and not re.search(r"\b(add|create|schedule|delete|remove)\b", lower):
        return AgentDecision(
            intent="summary",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    # 8. List / Check Tasks — STRICTLY require a task/schedule keyword so general questions route to LLM
    if TASK_WORD_RE.search(lower) and not re.match(
        r"^(?:please\s+)?(?:add|create|new|schedule|set|remind\s+me\s+to|delete|remove|mark|complete|finish)\b",
        lower,
    ):
        if (
            re.search(
                r"\b(show|list|view|get|check|read|what|which|any|how\s+many|baki\s+ache|task\s+ache|ki\s+ki\s+task|amar\s+tasks?|pending\s+tasks?|expired\s+tasks?|overdue\s+tasks?|completed\s+tasks?|my\s+tasks?)\b",
                lower,
            )
            or re.fullmatch(r"(pending|upcoming|due|expired|overdue|completed|done|tasks|all tasks)", lower)
        ):
            status_filter = "all"
            if re.search(r"\b(pending|upcoming|due|baki|remaining|left)\b", lower):
                status_filter = "pending"
            elif re.search(r"\b(expired|overdue|missed|late)\b", lower):
                status_filter = "expired"
            elif re.search(r"\b(done|completed|finished)\b", lower):
                status_filter = "done"
            return AgentDecision(
                intent="list_tasks",
                filter_status=status_filter,
                wake_triggered=wake_detected,
                raw_input=raw_text,
            )

    # 9. Explicit Reminder Check
    if re.search(r"\b(test\s+notification|check\s+reminders?|trigger\s+reminders?|notify\s+me\s+now|send\s+reminder)\b", lower):
        return AgentDecision(
            intent="test_reminder",
            wake_triggered=wake_detected,
            raw_input=raw_text,
        )

    # 10. Explicit Add / Create / Remind Me To <Task> (English & Banglish)
    add_prefixes = (
        r"^(?:please\s+)?(?:add|create|schedule|new|make|put|insert)\s+(?:a\s+)?(?:new\s+)?(?:task\s*(?:to|for|named|called)?\s*)?(.+)$",
        r"^(?:please\s+)?remind\s+me\s+(?:to\s+)?(.+)$",
        r"^(.+?)\s+(?:task\s*(?:ta|ti)?\s*)?(?:add|jog|set|schedule)\s*(?:koro|kore\s*dao|dao|din)$",
    )
    for pat in add_prefixes:
        m = re.match(pat, command, flags=re.I)
        if m:
            payload = m.group(1).strip()
            return _build_add_decision(
                payload=payload,
                ref=ref,
                default_reminder_minutes=default_reminder_minutes,
                wake_detected=wake_detected,
                raw_text=raw_text,
            )

    # 11. Implicit task addition ONLY when wake-triggered AND clearly NOT a question
    if (
        wake_detected
        and not command.rstrip().endswith("?")
        and not QUESTION_START_RE.match(command)
    ):
        _, cleaned_probe, has_time = extract_natural_datetime(command, reference=ref)
        if has_time and cleaned_probe and len(cleaned_probe) >= 3:
            return _build_add_decision(
                payload=command,
                ref=ref,
                default_reminder_minutes=default_reminder_minutes,
                wake_detected=wake_detected,
                raw_text=raw_text,
            )

    # Route everything else (general chat, complex Bangla/Banglish, nuanced questions) to LLM
    return AgentDecision(
        intent="unknown",
        reply="",
        wake_triggered=wake_detected,
        raw_input=raw_text,
        confidence=0.25,
    )


def _build_add_decision(
    payload: str,
    ref: datetime,
    default_reminder_minutes: int,
    wake_detected: bool,
    raw_text: str,
) -> AgentDecision:
    working = payload.strip()

    rem_minutes = default_reminder_minutes
    rem_match = re.search(
        r"\b(?:remind(?:er)?)\s+(\d+)\s*(?:minutes?|mins?|m)\s+before\b",
        working,
        flags=re.I,
    )
    if rem_match:
        rem_minutes = int(rem_match.group(1))
        working = (working[: rem_match.start()] + " " + working[rem_match.end() :]).strip()

    priority = "medium"
    for prio_level, phrases in PRIORITY_KEYWORDS.items():
        for phrase in sorted(phrases, key=len, reverse=True):
            p_re = re.search(rf"\b(?:with\s+)?{re.escape(phrase)}(?:\s+priority)?\b", working, re.I)
            if p_re:
                priority = prio_level
                working = (working[: p_re.start()] + " " + working[p_re.end() :]).strip()
                break
        if priority != "medium":
            break

    category: Optional[str] = None
    cat_re = re.search(
        r"(?:#(study|work|personal|health|finance|general)\b|\bcategory\s+(study|work|personal|health|finance|general)\b)",
        working,
        re.I,
    )
    if cat_re:
        category = (cat_re.group(1) or cat_re.group(2)).lower()
        working = (working[: cat_re.start()] + " " + working[cat_re.end() :]).strip()

    dt, task_title, _ = extract_natural_datetime(working, reference=ref)
    task_title = _clean_task_target(task_title) or "Untitled Task"

    if not category:
        category = infer_category(task_title)

    return AgentDecision(
        intent="add_task",
        task_name=task_title,
        scheduled_time=dt.strftime(DATETIME_FMT),
        priority=priority,
        category=category,
        reminder_minutes=rem_minutes,
        wake_triggered=wake_detected,
        raw_input=raw_text,
    )


def infer_category(title: str) -> str:
    lower = title.lower()
    for cat, words in CATEGORY_KEYWORDS.items():
        if any(w in lower for w in words):
            return cat
    return "general"


def _clean_task_target(text: Optional[str]) -> str:
    if not text:
        return ""
    out = re.sub(r"\s+", " ", text).strip(" \"'`,.-?!")
    out = re.sub(r"^(?:task|named|called|titled|to|for)\s+", "", out, flags=re.I)
    out = re.sub(r"\s+(?:task|please)$", "", out, flags=re.I)
    return out.strip(" \"'`,.-?!")
