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
    timeout: float = 5.0,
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


