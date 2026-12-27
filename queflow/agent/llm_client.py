"""Multi-provider LLM client for Kiuee (Local Ollama, Google Gemini, OpenAI-compatible)."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from datetime import datetime
from typing import Any, Dict, List, Optional

from queflow.config import KiueeConfig
from queflow.models import DATETIME_FMT, AgentDecision, TaskItem, now_local


def _http_json(
    url: str,
    method: str = "GET",
    payload: Optional[Dict[str, Any]] = None,
    headers: Optional[Dict[str, str]] = None,
    timeout: float = 12.0,
) -> Optional[Dict[str, Any]]:
    """Dependency-free JSON HTTP helper using stdlib urllib.request."""
    req_headers = {"Accept": "application/json"}
    if headers:
        req_headers.update(headers)
    body: Optional[bytes] = None
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        req_headers.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=body, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if 200 <= resp.status < 300:
                raw = resp.read().decode("utf-8", errors="replace")
                return json.loads(raw)
    except (urllib.error.URLError, TimeoutError, ValueError, OSError):
        return None
    return None


SYSTEM_SCHEMA_PROMPT = """You are Kiuee, a calm, natural, human-sounding assistant inside Queflow (a task scheduler).
Current local time: {now_str} ({weekday}).
Existing tasks:
{tasks_context}

STRICT RULES:
1. Talk like a real helpful person — concise, direct, warm, ZERO fluff, ZERO robotic phrases, ZERO emojis.
2. Mirror the user's language (English, Bangla, or Banglish).
3. Answer ONLY what the user asked in 1 short sentence. Do NOT add unsolicited advice, reminders, or extra details.
4. Only use a mutation intent (add_task, complete_task, delete_task, bulk_delete, reschedule_task, snooze_task) if the user clearly asked to change a task. For normal questions or chatting, use intent="chat".
5. NEVER invent a task_id. Only copy an exact numeric ID from Existing tasks above, otherwise use null.

Return ONLY one valid JSON object:
{{
  "intent": "add_task" | "complete_task" | "delete_task" | "bulk_delete" | "reschedule_task" | "snooze_task" | "list_tasks" | "summary" | "chat",
  "task_id": integer or null,
  "task_name": string or null,
  "target_query": string or null,
  "scheduled_time": "YYYY-MM-DD HH:MM:SS" or null,
  "priority": "low" | "medium" | "high" | "urgent",
  "category": "general" | "study" | "work" | "personal" | "health" | "finance",
  "snooze_minutes": integer or null,
  "filter_status": "all" | "pending" | "done" | "expired" or null,
  "bulk_scope": "done" | "expired" or null,
  "reply": "Exact, short, natural human reply"
}}"""


class KiueeLLMClient:
    """Connects Kiuee to local Ollama (`qwen3.5:2b`, etc.) or cloud LLMs with graceful fallback."""

    def __init__(self, config: KiueeConfig) -> None:
        self.config = config
        self._cached_ollama_model: Optional[str] = None
        self._ollama_checked: bool = False

    def detect_ollama_model(self) -> Optional[str]:
        """Return an available local Ollama model name if Ollama daemon is reachable."""
        if self._ollama_checked:
            return self._cached_ollama_model
        self._ollama_checked = True
        data = _http_json(
            f"{self.config.ollama_base_url.rstrip('/')}/api/tags",
            method="GET",
            timeout=1.5,
        )
        if not data:
            return None
        models = [m.get("name", "") for m in data.get("models", []) if m.get("name")]
        if not models:
            return None
        preferred = self.config.ollama_model
        if preferred in models:
            self._cached_ollama_model = preferred
        else:
            prefix_matches = [m for m in models if m.startswith(preferred.split(":")[0])]
            self._cached_ollama_model = prefix_matches[0] if prefix_matches else models[0]
        return self._cached_ollama_model

    def active_provider_label(self) -> str:
        mode = self.config.llm_provider.lower()
        if mode in ("nlu", "offline"):
            return "Offline NLU"
        if mode in ("auto", "ollama"):
            model = self.detect_ollama_model()
            if model:
                return f"Ollama · {model}"
            if mode == "ollama":
                return "Offline NLU"
        if mode in ("auto", "gemini") and self.config.gemini_api_key:
            return f"Gemini · {self.config.gemini_model}"
        if mode in ("auto", "openai") and self.config.openai_api_key:
            return f"OpenAI · {self.config.openai_model}"
        return "Offline NLU"

    def interpret(
        self,
        user_text: str,
        tasks: List[TaskItem],
        reference: Optional[datetime] = None,
        history: Optional[List[Dict[str, str]]] = None,
    ) -> Optional[AgentDecision]:
        """Query the configured LLM provider with short chat history and parse JSON AgentDecision."""
        mode = self.config.llm_provider.lower()
        if mode in ("nlu", "offline"):
            return None

        ref = reference or now_local()
        system_prompt = self._build_system_prompt(tasks, ref)

        messages: List[Dict[str, str]] = [{"role": "system", "content": system_prompt}]
        if history:
            for turn in history[-4:]:
                u_msg = str(turn.get("user_text") or "").strip()
                a_msg = str(turn.get("assistant_reply") or "").strip()
                if u_msg:
                    messages.append({"role": "user", "content": u_msg})
                if a_msg:
                    messages.append({"role": "assistant", "content": a_msg})
        messages.append({"role": "user", "content": user_text})

        raw_json: Optional[str] = None
        used_provider = ""

        if mode in ("auto", "ollama"):
            model = self.detect_ollama_model()
            if model:
                raw_json = self._call_ollama(model, messages)
                used_provider = f"ollama:{model}"

        if raw_json is None and mode in ("auto", "gemini") and self.config.gemini_api_key:
            raw_json = self._call_gemini(system_prompt, user_text)
            used_provider = f"gemini:{self.config.gemini_model}"

        if raw_json is None and mode in ("auto", "openai") and self.config.openai_api_key:
            raw_json = self._call_openai(messages)
            used_provider = f"openai:{self.config.openai_model}"

        if not raw_json:
            return None

        parsed = _extract_json_dict(raw_json)
        if not parsed or "intent" not in parsed:
            return None

        intent = str(parsed.get("intent") or "chat")
        valid_ids = {t.id for t in tasks}
        raw_tid = _safe_int(parsed.get("task_id"))
        safe_tid = raw_tid if (raw_tid in valid_ids and intent != "add_task") else None

        return AgentDecision(
            intent=intent,
            reply=str(parsed.get("reply") or "").strip(),
            task_id=safe_tid,
            task_name=_safe_str(parsed.get("task_name")),
            target_query=_safe_str(parsed.get("target_query")) or _safe_str(parsed.get("task_name")),
            scheduled_time=_safe_str(parsed.get("scheduled_time")),
            priority=str(parsed.get("priority") or "medium").lower(),
            category=str(parsed.get("category") or "general").lower(),
            snooze_minutes=_safe_int(parsed.get("snooze_minutes")),
            filter_status=_safe_str(parsed.get("filter_status")),
            bulk_scope=_safe_str(parsed.get("bulk_scope")),
            provider=used_provider,
            raw_input=user_text,
        )

    def _build_system_prompt(self, tasks: List[TaskItem], ref: datetime) -> str:
        if not tasks:
            ctx = "(none)"
        else:
            lines = [
                f"- #{t.id}: '{t.task}' | {t.time} | {t.status_key(ref)} | {t.priority}"
                for t in tasks[:25]
            ]
            ctx = "\n".join(lines)
        return SYSTEM_SCHEMA_PROMPT.format(
            now_str=ref.strftime(DATETIME_FMT),
            weekday=ref.strftime("%A"),
            tasks_context=ctx,
        )

    def _call_ollama(self, model: str, messages: List[Dict[str, str]]) -> Optional[str]:
        data = _http_json(
            f"{self.config.ollama_base_url.rstrip('/')}/api/chat",
            method="POST",
            payload={
                "model": model,
                "stream": False,
                "format": "json",
                "think": False,
                "options": {"temperature": 0.2, "num_predict": 180},
                "messages": messages,
            },
            timeout=self.config.llm_timeout_seconds,
        )
        if data:
            return data.get("message", {}).get("content")
        return None

    def _call_gemini(self, system_prompt: str, user_text: str) -> Optional[str]:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.config.gemini_model}:generateContent?key={self.config.gemini_api_key}"
        )
        data = _http_json(
            url,
            method="POST",
            payload={
                "systemInstruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": user_text}]}],
                "generationConfig": {
                    "temperature": 0.2,
                    "responseMimeType": "application/json",
                },
            },
            timeout=self.config.llm_timeout_seconds,
        )
        if data:
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts:
                    return parts[0].get("text")
        return None

    def _call_openai(self, messages: List[Dict[str, str]]) -> Optional[str]:
        data = _http_json(
            f"{self.config.openai_base_url.rstrip('/')}/chat/completions",
            method="POST",
            headers={"Authorization": f"Bearer {self.config.openai_api_key}"},
            payload={
                "model": self.config.openai_model,
                "temperature": 0.2,
                "response_format": {"type": "json_object"},
                "messages": messages,
            },
            timeout=self.config.llm_timeout_seconds,
        )
        if data and data.get("choices"):
            return data["choices"][0].get("message", {}).get("content")
        return None


def _extract_json_dict(raw: str) -> Optional[Dict[str, Any]]:
    cleaned = raw.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        obj = json.loads(cleaned)
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.S)
        if match:
            try:
                obj = json.loads(match.group(0))
                return obj if isinstance(obj, dict) else None
            except json.JSONDecodeError:
                return None
    return None


def _safe_int(val: Any) -> Optional[int]:
    if val is None or val == "":
        return None
    try:
        return int(val)
    except (TypeError, ValueError):
        return None


def _safe_str(val: Any) -> Optional[str]:
    if val is None:
        return None
    s = str(val).strip()
    return s if s else None
