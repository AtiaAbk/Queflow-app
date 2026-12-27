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
    flex-wrap: wrap;
    gap: 10px 14px;
    background: linear-gradient(135deg, rgba(15, 28, 63, 0.92), rgba(20, 42, 92, 0.88));
    border: 1px solid rgba(99, 179, 237, 0.28);
    border-radius: 16px;
    padding: 12px 16px;
    box-shadow: 0 8px 24px rgba(0, 40, 120, 0.28);
  }}
  .left-group {{ display: flex; align-items: center; gap: 12px; flex: 1 1 230px; min-width: 0; }}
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
  button {{
    border: 1px solid rgba(148, 163, 184, 0.28);
    background: rgba(30, 58, 138, 0.55);
    color: #e2e8f0;
    font-size: 0.74rem;
    font-weight: 600;
    padding: 7px 11px;
    border-radius: 10px;
    cursor: pointer;
    transition: all 0.2s ease;
  }}
  button:hover {{ background: rgba(37, 99, 235, 0.75); border-color: rgba(147, 197, 253, 0.55); }}
  button.active {{
    background: linear-gradient(135deg, #059669, #047857);
    border-color: rgba(110, 231, 183, 0.55);
    color: #ffffff;
  }}
</style>
</head>
<body>
<div class="orb-panel">
  <div class="left-group">
    <div id="orb" class="orb" title="Click to talk to Kiuee">🎙️</div>
    <div class="status-box">
      <div class="status-title">
        <span>Kiuee Voice Assistant</span>
        <span id="modeBadge" class="badge">Standby</span>
      </div>
      <div id="transcript" class="transcript">Say "Hey Kiuee, add lab report tomorrow at 5pm" or tap Mic</div>
    </div>
  </div>
  <div class="controls">
    <button id="wakeBtn" type="button">👂 Wake: "Hey Kiuee"</button>
    <button id="pttBtn" type="button">🎤 Speak Command</button>
  </div>
</div>

<script>
(function() {{
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  const orb = document.getElementById('orb');
  const badge = document.getElementById('modeBadge');
  const transcriptEl = document.getElementById('transcript');
  const wakeBtn = document.getElementById('wakeBtn');
  const pttBtn = document.getElementById('pttBtn');

  const latestReply = {reply_json};
  const ttsEnabled = {tts_flag};

  // Speak latest Kiuee response once per unique reply
  if (ttsEnabled && latestReply && 'speechSynthesis' in window) {{
    const lastKey = sessionStorage.getItem('kiuee_last_spoken') || '';
    if (lastKey !== latestReply) {{
      sessionStorage.setItem('kiuee_last_spoken', latestReply);
      try {{
        window.speechSynthesis.cancel();
        const cleanText = latestReply.replace(/[*_`~#>]/g, ' ');
        const utter = new SpeechSynthesisUtterance(cleanText);
        utter.rate = 1.03;
        utter.pitch = 1.04;
        window.speechSynthesis.speak(utter);
      }} catch (e) {{}}
    }}
  }}

  if (!SpeechRec) {{
    badge.textContent = 'Text Mode';
    transcriptEl.textContent = 'Browser Web Speech unavailable — use chat box or run python kiuee.py for desktop mic.';
    wakeBtn.disabled = true;
    pttBtn.disabled = true;
    return;
  }}

  let wakeMode = false;
  let awaitingFollowup = false;
  let rec = null;

  const WAKE_REGEX = /\\b(hey\\s+kiuee|hi\\s+kiuee|hello\\s+kiuee|ok\\s+kiuee|hey\\s+queue|hey\\s+cue|hey\\s+quee|hey\\s+kiwi|hey\\s+kiui|hey\\s+queflow|hey\\s+cueflow|kiuee)\\b[,:!?\\s]*(.*)/i;

  function submitToStreamlit(commandText) {{
    if (!commandText || !commandText.trim()) return;
    const finalCmd = commandText.trim();
    transcriptEl.textContent = '⚡ Executing: "' + finalCmd + '"';
    try {{
      const parentDoc = window.parent.document;
      const inputs = parentDoc.querySelectorAll('input[type="text"], textarea');
      let targetInput = null;
      for (const el of inputs) {{
        const label = (el.getAttribute('aria-label') || el.getAttribute('placeholder') || '').toLowerCase();
        if (label.includes('kiuee')) {{
          targetInput = el;
          break;
        }}
      }}
      if (targetInput) {{
        const proto = targetInput.tagName.toLowerCase() === 'textarea'
          ? window.parent.HTMLTextAreaElement.prototype
          : window.parent.HTMLInputElement.prototype;
        const nativeSetter = Object.getOwnPropertyDescriptor(proto, 'value').set;
        nativeSetter.call(targetInput, finalCmd);
        targetInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
        targetInput.dispatchEvent(new Event('change', {{ bubbles: true }}));

        setTimeout(() => {{
          // Click Send button or submit chat input
          const buttons = parentDoc.querySelectorAll('button');
          for (const btn of buttons) {{
            const txt = (btn.innerText || btn.getAttribute('aria-label') || '').toLowerCase();
            if (txt.includes('send to kiuee') || btn.getAttribute('data-testid') === 'stChatInputSubmitButton') {{
              btn.click();
              return;
            }}
          }}
          targetInput.dispatchEvent(new KeyboardEvent('keydown', {{ key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true }}));
        }}, 90);
      }}
    }} catch (err) {{
      transcriptEl.textContent = 'Heard: "' + finalCmd + '" (paste in Kiuee chat below)';
    }}
  }}

  function speakAck(msg) {{
    if (!('speechSynthesis' in window)) return;
    try {{
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(msg);
      u.rate = 1.06;
      window.speechSynthesis.speak(u);
    }} catch (e) {{}}
  }}

  function startOneShotCapture() {{
    stopRec();
    rec = new SpeechRec();
    rec.lang = 'en-US';
    rec.interimResults = true;
    rec.continuous = false;

    orb.className = 'orb awake';
    badge.className = 'badge awake';
    badge.textContent = 'Listening...';
    transcriptEl.textContent = 'Speak your command now...';

    rec.onresult = (event) => {{
      let text = '';
      let isFinal = false;
      for (let i = event.resultIndex; i < event.results.length; i++) {{
        text += event.results[i][0].transcript;
        if (event.results[i].isFinal) isFinal = true;
      }}
      transcriptEl.textContent = '🎙️ "' + text.trim() + '"';
      if (isFinal && text.trim()) {{
        submitToStreamlit(text.trim());
      }}
    }};

    rec.onend = () => {{
      if (wakeMode) {{
        startWakeLoop();
      }} else {{
        orb.className = 'orb';
        badge.className = 'badge';
        badge.textContent = 'Standby';
      }}
    }};

    rec.onerror = () => {{
      orb.className = 'orb';
      badge.className = 'badge';
      badge.textContent = 'Standby';
    }};

    rec.start();
  }}

  function startWakeLoop() {{
    stopRec();
    rec = new SpeechRec();
    rec.lang = 'en-US';
    rec.interimResults = false;
    rec.continuous = true;

    orb.className = awaitingFollowup ? 'orb awake' : 'orb listening';
    badge.className = awaitingFollowup ? 'badge awake' : 'badge';
    badge.textContent = awaitingFollowup ? 'Kiuee Awake' : 'Say "Hey Kiuee"';

    rec.onresult = (event) => {{
      const latest = event.results[event.results.length - 1];
      if (!latest || !latest.isFinal) return;
      const phrase = (latest[0].transcript || '').trim();
      if (!phrase) return;

      if (awaitingFollowup) {{
        awaitingFollowup = false;
        orb.className = 'orb listening';
        badge.className = 'badge';
        badge.textContent = 'Say "Hey Kiuee"';
        submitToStreamlit('Hey Kiuee ' + phrase);
        return;
      }}

      const m = phrase.match(WAKE_REGEX);
      if (m) {{
        const trailing = (m[2] || '').trim();
        if (trailing.length > 1) {{
          submitToStreamlit('Hey Kiuee ' + trailing);
        }} else {{
          awaitingFollowup = true;
          orb.className = 'orb awake';
          badge.className = 'badge awake';
          badge.textContent = 'Kiuee Awake!';
          transcriptEl.textContent = '🟢 Yes? Tell Kiuee what task to add, complete, or delete...';
          speakAck("Yes? I'm listening!");
        }}
      }} else {{
        transcriptEl.textContent = 'Heard: "' + phrase + '" (waiting for "Hey Kiuee")';
      }}
    }};

    rec.onend = () => {{
      if (wakeMode) {{
        setTimeout(() => {{ if (wakeMode) try {{ rec.start(); }} catch(e){{}} }}, 250);
      }}
    }};

    try {{ rec.start(); }} catch (e) {{}}
  }}

  function stopRec() {{
    if (rec) {{
      try {{ rec.onend = null; rec.stop(); }} catch (e) {{}}
      rec = null;
    }}
  }}

  wakeBtn.addEventListener('click', () => {{
    wakeMode = !wakeMode;
    awaitingFollowup = false;
    if (wakeMode) {{
      wakeBtn.classList.add('active');
      wakeBtn.textContent = '🟢 Wake Active ("Hey Kiuee")';
      transcriptEl.textContent = 'Listening continuously for "Hey Kiuee"...';
      if ('Notification' in window && Notification.permission === 'default') {{
        Notification.requestPermission();
      }}
      startWakeLoop();
    }} else {{
      wakeBtn.classList.remove('active');
      wakeBtn.textContent = '👂 Wake: "Hey Kiuee"';
      stopRec();
      orb.className = 'orb';
      badge.className = 'badge';
      badge.textContent = 'Standby';
      transcriptEl.textContent = 'Wake listener paused. Tap Mic or re-enable "Hey Kiuee".';
    }}
  }});

  pttBtn.addEventListener('click', () => startOneShotCapture());
  orb.addEventListener('click', () => startOneShotCapture());
}})();
</script>
</body>
</html>
"""
