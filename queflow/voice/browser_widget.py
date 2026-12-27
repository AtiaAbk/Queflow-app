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
  body {{ background: transparent; color: #e2e8f0; overflow: hidden; }}
  .orb-panel {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    background: linear-gradient(135deg, rgba(15, 28, 63, 0.92), rgba(20, 42, 92, 0.88));
    border: 1px solid rgba(99, 179, 237, 0.28);
    border-radius: 16px;
    padding: 12px 16px;
    box-shadow: 0 8px 24px rgba(0, 40, 120, 0.28);
  }}
  .left-group {{ display: flex; align-items: center; gap: 14px; flex: 1; min-width: 0; }}
  .orb {{
    width: 46px; height: 46px; border-radius: 50%; flex-shrink: 0;
    background: radial-gradient(circle at 30% 30%, #64dcb4, #3b82f6 60%, #1d4ed8);
    box-shadow: 0 0 16px rgba(74, 158, 255, 0.55);
    display: flex; align-items: center; justify-content: center;
    font-size: 20px; cursor: pointer; transition: all 0.25s ease;
    border: 2px solid rgba(255,255,255,0.22);
  }}
  .orb.listening {{
    animation: pulseWake 1.6s infinite;
    background: radial-gradient(circle at 30% 30%, #38bdf8, #6366f1 65%, #312e81);
  }}
  .orb.awake {{
    animation: pulseActive 0.85s infinite;
    background: radial-gradient(circle at 30% 30%, #34d399, #10b981 60%, #065f46);
    box-shadow: 0 0 24px rgba(16, 185, 129, 0.85);
  }}
  @keyframes pulseWake {{
    0%, 100% {{ transform: scale(1); box-shadow: 0 0 14px rgba(56,189,248,0.5); }}
    50% {{ transform: scale(1.07); box-shadow: 0 0 24px rgba(99,102,241,0.85); }}
  }}
  @keyframes pulseActive {{
    0%, 100% {{ transform: scale(1.03); }}
    50% {{ transform: scale(1.13); }}
  }}
  .status-box {{ min-width: 0; flex: 1; }}
  .status-title {{
    font-size: 0.86rem; font-weight: 700; color: #f8fafc;
    display: flex; align-items: center; gap: 7px;
  }}
  .badge {{
    font-size: 0.66rem; font-weight: 700; padding: 2px 8px; border-radius: 99px;
    background: rgba(56, 189, 248, 0.18); color: #7dd3fc; border: 1px solid rgba(56,189,248,0.35);
    text-transform: uppercase; letter-spacing: 0.5px;
  }}
  .badge.awake {{
    background: rgba(16, 185, 129, 0.22); color: #6ee7b7; border-color: rgba(16,185,129,0.45);
  }}
  .transcript {{
    font-size: 0.76rem; color: #93c5fd; margin-top: 3px;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }}
  .controls {{ display: flex; align-items: center; gap: 8px; flex-shrink: 0; }}
