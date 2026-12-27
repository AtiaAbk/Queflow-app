"""Embedded HTML5/Web Speech API 'Hey Kiuee' Voice Orb widget for Streamlit."""

from __future__ import annotations

import json


def build_kiuee_voice_orb_html(
    last_spoken_reply: str = "",
    tts_enabled: bool = True,
) -> str:
    """
    Build an interactive browser voice assistant widget that:
    1) Listens continuously for 'Hey Kiuee' (or one-tap push-to-talk) via Web Speech API,
    2) Injects recognized voice commands directly into Streamlit's Kiuee command input & submits,
    3) Speaks Kiuee's response via browser SpeechSynthesis when enabled.
    """
    reply_json = json.dumps(last_spoken_reply or "")
    tts_flag = "true" if tts_enabled else "false"

    return f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Sora', system-ui, sans-serif; }}
