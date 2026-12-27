"""Friendly, tactile, borderless shadow-elevated 'Hey Kiuee' Voice Assistant card."""

from __future__ import annotations

import json


def build_kiuee_voice_orb_html(
    last_spoken_reply: str = "",
    tts_enabled: bool = True,
) -> str:
    """Render an intuitive, colorful, shadow-separated voice control card with vector symbols."""
    reply_json = json.dumps(last_spoken_reply or "")
    tts_flag = "true" if tts_enabled else "false"

    return f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700&family=Sora:wght@600;700&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: transparent;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    color: #f1f5f9;
    padding: 6px 4px 12px 4px;
    overflow: hidden;
  }}
  .voice-card {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 14px;
    background: linear-gradient(135deg, #162447 0%, #1b2d59 55%, #17274d 100%);
    border: none;
    border-radius: 20px;
    padding: 16px 20px;
    box-shadow: 0 14px 34px rgba(5, 11, 28, 0.52), 0 3px 10px rgba(0, 0, 0, 0.25);
    transition: transform 0.22s ease, box-shadow 0.22s ease;
  }}
  .voice-card.listening {{
    background: linear-gradient(135deg, #192a56 0%, #233876 100%);
    box-shadow: 0 16px 38px rgba(37, 99, 235, 0.32), 0 4px 12px rgba(0, 0, 0, 0.28);
  }}
  .voice-card.awake {{
    background: linear-gradient(135deg, #0d3b38 0%, #115e59 100%);
    box-shadow: 0 16px 38px rgba(16, 185, 129, 0.36), 0 4px 12px rgba(0, 0, 0, 0.28);
  }}
  .left {{
    display: flex;
    align-items: center;
    gap: 15px;
    flex: 1 1 240px;
    min-width: 0;
  }}
  .orb-btn {{
    width: 52px;
    height: 52px;
    border-radius: 16px;
    border: none;
    background: linear-gradient(135deg, #3b82f6, #2dd4bf);
    color: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    flex-shrink: 0;
    box-shadow: 0 8px 20px rgba(45, 212, 191, 0.35);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
  }}
  .orb-btn:hover {{
    transform: translateY(-2px) scale(1.03);
    box-shadow: 0 12px 26px rgba(59, 130, 246, 0.5);
  }}
  .orb-btn.listening {{
    background: linear-gradient(135deg, #6366f1, #38bdf8);
    animation: breathe 1.8s ease-in-out infinite;
  }}
  .orb-btn.awake {{
    background: linear-gradient(135deg, #10b981, #34d399);
    animation: breatheFast 0.9s ease-in-out infinite;
  }}
  @keyframes breathe {{
    0%, 100% {{ transform: scale(1); box-shadow: 0 8px 20px rgba(99, 102, 241, 0.45); }}
    50% {{ transform: scale(1.06); box-shadow: 0 12px 28px rgba(56, 189, 248, 0.65); }}
  }}
  @keyframes breatheFast {{
    0%, 100% {{ transform: scale(1.02); box-shadow: 0 8px 22px rgba(16, 185, 129, 0.55); }}
    50% {{ transform: scale(1.1); box-shadow: 0 14px 30px rgba(52, 211, 153, 0.8); }}
  }}
  .info {{ min-width: 0; flex: 1; }}
  .title-line {{
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 4px;
  }}
  .name {{
    font-family: 'Sora', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: #ffffff;
    letter-spacing: -0.01em;
  }}
  .pill {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.72rem;
    font-weight: 700;
    color: #bae6fd;
    background: rgba(14, 165, 233, 0.18);
    padding: 3px 10px;
    border-radius: 999px;
  }}
  .pill-dot {{
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #38bdf8;
  }}
  .pill.awake {{
    color: #a7f3d0;
    background: rgba(16, 185, 129, 0.24);
  }}
  .pill.awake .pill-dot {{ background: #34d399; }}
  .hint {{
    font-size: 0.82rem;
    color: #cbd5e1;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .btn-group {{
    display: flex;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;
  }}
  .action-btn {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
    border: none;
    border-radius: 13px;
    padding: 10px 15px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.82rem;
    font-weight: 700;
    cursor: pointer;
    transition: transform 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;
  }}
  .btn-wake {{
    background: rgba(255, 255, 255, 0.1);
    color: #e2e8f0;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.18);
  }}
  .btn-wake:hover {{
    background: rgba(255, 255, 255, 0.17);
    transform: translateY(-2px);
  }}
  .btn-wake.active {{
    background: linear-gradient(135deg, #10b981, #059669);
    color: #ffffff;
    box-shadow: 0 6px 18px rgba(16, 185, 129, 0.45);
  }}
  .btn-talk {{
    background: linear-gradient(135deg, #3b82f6, #2563eb);
    color: #ffffff;
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.42);
  }}
  .btn-talk:hover {{
    background: linear-gradient(135deg, #2563eb, #1d4ed8);
    transform: translateY(-2px);
    box-shadow: 0 9px 22px rgba(37, 99, 235, 0.58);
  }}
  svg {{ display: block; }}
</style>
</head>
<body>
<div id="card" class="voice-card">
  <div class="left">
    <button id="orb" class="orb-btn" type="button" title="Tap to speak with Kiuee">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/>
        <path d="M19 10v2a7 7 0 0 1-14 0v-2"/>
        <line x1="12" x2="12" y1="19" y2="22"/>
      </svg>
    </button>
    <div class="info">
      <div class="title-line">
        <span class="name">Kiuee Voice Assistant</span>
        <span id="badge" class="pill"><span class="pill-dot"></span><span id="badgeText">Ready</span></span>
      </div>
      <div id="transcript" class="hint">Tap "Tap to Speak" or enable "Hey Kiuee" hands-free mode</div>
    </div>
  </div>
  <div class="btn-group">
    <button id="wakeBtn" class="action-btn btn-wake" type="button">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round">
        <path d="M3 10v4"/><path d="M7.5 6v12"/><path d="M12 3v18"/><path d="M16.5 7v10"/><path d="M21 10v4"/>
      </svg>
      <span id="wakeLabel">Hey Kiuee: Off</span>
    </button>
    <button id="pttBtn" class="action-btn btn-talk" type="button">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/>
        <path d="M19 10v2a7 7 0 0 1-14 0v-2"/>
      </svg>
      <span>Tap to Speak</span>
    </button>
  </div>
</div>

<script>
(function() {{
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  const card = document.getElementById('card');
  const orb = document.getElementById('orb');
  const badge = document.getElementById('badge');
  const badgeText = document.getElementById('badgeText');
  const transcriptEl = document.getElementById('transcript');
  const wakeBtn = document.getElementById('wakeBtn');
  const wakeLabel = document.getElementById('wakeLabel');
  const pttBtn = document.getElementById('pttBtn');

  const latestReply = {reply_json};
  const ttsEnabled = {tts_flag};

  if (ttsEnabled && latestReply && 'speechSynthesis' in window) {{
    const lastKey = sessionStorage.getItem('kiuee_last_spoken') || '';
    if (lastKey !== latestReply) {{
      sessionStorage.setItem('kiuee_last_spoken', latestReply);
      try {{
        window.speechSynthesis.cancel();
        const cleanText = latestReply.replace(/[*_`~#>]/g, ' ');
        const utter = new SpeechSynthesisUtterance(cleanText);
        utter.rate = 1.03;
        window.speechSynthesis.speak(utter);
      }} catch (e) {{}}
    }}
  }}

  if (!SpeechRec) {{
    badgeText.textContent = 'Text Mode';
    transcriptEl.textContent = 'Type your task command in the box below';
    wakeBtn.disabled = true;
    pttBtn.disabled = true;
    return;
  }}

  let wakeMode = false;
  let awaitingFollowup = false;
  let rec = null;

  const WAKE_REGEX = /\\b(hey\\s+kiuee|hi\\s+kiuee|hello\\s+kiuee|ok\\s+kiuee|hey\\s+queue|hey\\s+cue|hey\\s+quee|hey\\s+kiwi|hey\\s+kiui|hey\\s+queflow|hey\\s+cueflow|kiuee)\\b[,:!?\\s]*(.*)/i;

  function setVisualState(mode) {{
    card.className = 'voice-card' + (mode ? ' ' + mode : '');
    orb.className = 'orb-btn' + (mode ? ' ' + mode : '');
    badge.className = 'pill' + (mode === 'awake' ? ' awake' : '');
  }}

  function submitToStreamlit(commandText) {{
    if (!commandText || !commandText.trim()) return;
    const finalCmd = commandText.trim();
    transcriptEl.textContent = 'Running: "' + finalCmd + '"';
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
          const buttons = parentDoc.querySelectorAll('button');
          for (const btn of buttons) {{
            const txt = (btn.innerText || btn.getAttribute('aria-label') || '').toLowerCase();
            if (txt.includes('send') || txt.includes('ask kiuee') || btn.getAttribute('data-testid') === 'stChatInputSubmitButton') {{
              btn.click();
              return;
            }}
          }}
          targetInput.dispatchEvent(new KeyboardEvent('keydown', {{ key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true }}));
        }}, 90);
      }}
    }} catch (err) {{
      transcriptEl.textContent = finalCmd;
    }}
  }}

  function speakAck(msg) {{
    if (!('speechSynthesis' in window)) return;
    try {{
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(msg);
      u.rate = 1.05;
      window.speechSynthesis.speak(u);
    }} catch (e) {{}}
  }}

  function startOneShotCapture() {{
    stopRec();
    rec = new SpeechRec();
    rec.lang = 'en-US';
    rec.interimResults = true;
    rec.continuous = false;

    setVisualState('awake');
    badgeText.textContent = 'Listening...';
    transcriptEl.textContent = 'Go ahead, speak your task command...';

    rec.onresult = (event) => {{
      let text = '';
      let isFinal = false;
      for (let i = event.resultIndex; i < event.results.length; i++) {{
        text += event.results[i][0].transcript;
        if (event.results[i].isFinal) isFinal = true;
      }}
      transcriptEl.textContent = '"' + text.trim() + '"';
      if (isFinal && text.trim()) {{
        submitToStreamlit(text.trim());
      }}
    }};

    rec.onend = () => {{
      if (wakeMode) {{
        startWakeLoop();
      }} else {{
        setVisualState('');
        badgeText.textContent = 'Ready';
      }}
    }};

    rec.onerror = () => {{
      setVisualState('');
      badgeText.textContent = 'Ready';
    }};

    rec.start();
  }}

  function startWakeLoop() {{
    stopRec();
    rec = new SpeechRec();
    rec.lang = 'en-US';
    rec.interimResults = false;
    rec.continuous = true;

    setVisualState(awaitingFollowup ? 'awake' : 'listening');
    badgeText.textContent = awaitingFollowup ? 'Listening' : 'Hey Kiuee';

    rec.onresult = (event) => {{
      const latest = event.results[event.results.length - 1];
      if (!latest || !latest.isFinal) return;
      const phrase = (latest[0].transcript || '').trim();
      if (!phrase) return;

      if (awaitingFollowup) {{
        awaitingFollowup = false;
        setVisualState('listening');
        badgeText.textContent = 'Hey Kiuee';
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
          setVisualState('awake');
          badgeText.textContent = 'Awake';
          transcriptEl.textContent = "I'm listening — tell me what task to add, finish, or delete";
          speakAck("Yes? I'm listening.");
        }}
      }} else {{
        transcriptEl.textContent = 'Heard: "' + phrase + '"';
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
      wakeLabel.textContent = 'Hey Kiuee: On';
      transcriptEl.textContent = 'Say "Hey Kiuee" anytime to control your tasks';
      if ('Notification' in window && Notification.permission === 'default') {{
        Notification.requestPermission();
      }}
      startWakeLoop();
    }} else {{
      wakeBtn.classList.remove('active');
      wakeLabel.textContent = 'Hey Kiuee: Off';
      stopRec();
      setVisualState('');
      badgeText.textContent = 'Ready';
      transcriptEl.textContent = 'Tap "Tap to Speak" or enable "Hey Kiuee" hands-free mode';
    }}
  }});

  pttBtn.addEventListener('click', () => startOneShotCapture());
  orb.addEventListener('click', () => startOneShotCapture());
}})();
</script>
</body>
</html>
"""
