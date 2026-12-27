"""Minimal, professional HTML5/Web Speech API voice bar for Kiuee (SVG icons, zero emojis)."""

from __future__ import annotations

import json


def build_kiuee_voice_orb_html(
    last_spoken_reply: str = "",
    tts_enabled: bool = True,
) -> str:
    """Render a sleek Raycast/Linear-style voice bar with inline SVG icons and animated waveform."""
    reply_json = json.dumps(last_spoken_reply or "")
    tts_flag = "true" if tts_enabled else "false"

    return f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: transparent;
    color: #e4e4e7;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    overflow: hidden;
  }}
  .voice-strip {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px 14px;
    background: #11131a;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 10px 14px;
    transition: border-color 0.2s ease;
  }}
  .voice-strip.listening {{
    border-color: rgba(99, 102, 241, 0.45);
  }}
  .voice-strip.awake {{
    border-color: rgba(16, 185, 129, 0.55);
  }}
  .left {{
    display: flex;
    align-items: center;
    gap: 12px;
    flex: 1 1 220px;
    min-width: 0;
  }}
  .mic-trigger {{
    width: 34px;
    height: 34px;
    border-radius: 8px;
    background: #181b25;
    border: 1px solid rgba(255, 255, 255, 0.09);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    color: #a1a1aa;
    flex-shrink: 0;
    transition: all 0.18s ease;
  }}
  .mic-trigger:hover {{
    background: #202432;
    color: #f4f4f5;
    border-color: rgba(255, 255, 255, 0.18);
  }}
  .mic-trigger.listening {{
    color: #818cf8;
    background: rgba(99, 102, 241, 0.12);
    border-color: rgba(99, 102, 241, 0.38);
  }}
  .mic-trigger.awake {{
    color: #34d399;
    background: rgba(16, 185, 129, 0.14);
    border-color: rgba(16, 185, 129, 0.45);
  }}
  .meta {{
    min-width: 0;
    flex: 1;
  }}
  .title-row {{
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .label {{
    font-size: 0.8rem;
    font-weight: 600;
    color: #f4f4f5;
    letter-spacing: -0.01em;
  }}
  .state-pill {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #a1a1aa;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.07);
    padding: 2px 7px;
    border-radius: 4px;
  }}
  .dot {{
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #71717a;
  }}
  .state-pill.listening {{
    color: #a5b4fc;
    border-color: rgba(129, 140, 248, 0.3);
    background: rgba(99, 102, 241, 0.1);
  }}
  .state-pill.listening .dot {{
    background: #818cf8;
    animation: blink 1.4s infinite;
  }}
  .state-pill.awake {{
    color: #6ee7b7;
    border-color: rgba(52, 211, 153, 0.35);
    background: rgba(16, 185, 129, 0.12);
  }}
  .state-pill.awake .dot {{
    background: #10b981;
    animation: blink 0.75s infinite;
  }}
  @keyframes blink {{
    0%, 100% {{ opacity: 1; }}
    50% {{ opacity: 0.3; }}
  }}
  .sub {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.71rem;
    color: #71717a;
    margin-top: 2px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .actions {{
    display: flex;
    align-items: center;
    gap: 6px;
    flex-shrink: 0;
  }}
  .btn {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #171a24;
    color: #d4d4d8;
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 0.73rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.15s ease;
  }}
  .btn:hover {{
    background: #1f2330;
    color: #ffffff;
    border-color: rgba(255, 255, 255, 0.18);
  }}
  .btn.active {{
    background: rgba(16, 185, 129, 0.14);
    color: #6ee7b7;
    border-color: rgba(16, 185, 129, 0.4);
  }}
  svg {{ display: block; }}
</style>
</head>
<body>
<div id="strip" class="voice-strip">
  <div class="left">
    <div id="orb" class="mic-trigger" title="Voice input">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/>
        <path d="M19 10v2a7 7 0 0 1-14 0v-2"/>
        <line x1="12" x2="12" y1="19" y2="22"/>
      </svg>
    </div>
    <div class="meta">
      <div class="title-row">
        <span class="label">Kiuee Voice</span>
        <span id="modeBadge" class="state-pill"><span class="dot"></span><span id="badgeText">Idle</span></span>
      </div>
      <div id="transcript" class="sub">Wake phrase: "Hey Kiuee"</div>
    </div>
  </div>
  <div class="actions">
    <button id="wakeBtn" class="btn" type="button">
      <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M2 10v3"/><path d="M6 6v11"/><path d="M10 3v18"/><path d="M14 8v7"/><path d="M18 5v13"/><path d="M22 10v3"/>
      </svg>
      <span id="wakeLabel">Wake Word</span>
    </button>
    <button id="pttBtn" class="btn" type="button">
      <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3" fill="currentColor"/>
      </svg>
      <span>Dictate</span>
    </button>
  </div>
</div>

<script>
(function() {{
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  const strip = document.getElementById('strip');
  const orb = document.getElementById('orb');
  const badge = document.getElementById('modeBadge');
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
    badgeText.textContent = 'Unavailable';
    transcriptEl.textContent = 'Browser speech API unsupported';
    wakeBtn.disabled = true;
    pttBtn.disabled = true;
    return;
  }}

  let wakeMode = false;
  let awaitingFollowup = false;
  let rec = null;

  const WAKE_REGEX = /\\b(hey\\s+kiuee|hi\\s+kiuee|hello\\s+kiuee|ok\\s+kiuee|hey\\s+queue|hey\\s+cue|hey\\s+quee|hey\\s+kiwi|hey\\s+kiui|hey\\s+queflow|hey\\s+cueflow|kiuee)\\b[,:!?\\s]*(.*)/i;

  function setVisualState(mode) {{
    strip.className = 'voice-strip' + (mode ? ' ' + mode : '');
    orb.className = 'mic-trigger' + (mode ? ' ' + mode : '');
    badge.className = 'state-pill' + (mode ? ' ' + mode : '');
  }}

  function submitToStreamlit(commandText) {{
    if (!commandText || !commandText.trim()) return;
    const finalCmd = commandText.trim();
    transcriptEl.textContent = 'Command: ' + finalCmd;
    try {{
      const parentDoc = window.parent.document;
      const inputs = parentDoc.querySelectorAll('input[type="text"], textarea');
      let targetInput = null;
      for (const el of inputs) {{
        const label = (el.getAttribute('aria-label') || el.getAttribute('placeholder') || '').toLowerCase();
        if (label.includes('kiuee') || label.includes('command')) {{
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
            if (txt.includes('run') || txt.includes('send to kiuee') || btn.getAttribute('data-testid') === 'stChatInputSubmitButton') {{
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

    setVisualState('awake');
    badgeText.textContent = 'Listening';
    transcriptEl.textContent = 'Listening for command...';

    rec.onresult = (event) => {{
      let text = '';
      let isFinal = false;
      for (let i = event.resultIndex; i < event.results.length; i++) {{
        text += event.results[i][0].transcript;
        if (event.results[i].isFinal) isFinal = true;
      }}
      transcriptEl.textContent = text.trim();
      if (isFinal && text.trim()) {{
        submitToStreamlit(text.trim());
      }}
    }};

    rec.onend = () => {{
      if (wakeMode) {{
        startWakeLoop();
      }} else {{
        setVisualState('');
        badgeText.textContent = 'Idle';
      }}
    }};

    rec.onerror = () => {{
      setVisualState('');
      badgeText.textContent = 'Idle';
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
    badgeText.textContent = awaitingFollowup ? 'Active' : 'Armed';

    rec.onresult = (event) => {{
      const latest = event.results[event.results.length - 1];
      if (!latest || !latest.isFinal) return;
      const phrase = (latest[0].transcript || '').trim();
      if (!phrase) return;

      if (awaitingFollowup) {{
        awaitingFollowup = false;
        setVisualState('listening');
        badgeText.textContent = 'Armed';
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
          badgeText.textContent = 'Active';
          transcriptEl.textContent = 'Awaiting task command...';
          speakAck("Listening.");
        }}
      }} else {{
        transcriptEl.textContent = phrase;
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
      wakeLabel.textContent = 'Wake Armed';
      transcriptEl.textContent = 'Listening for "Hey Kiuee"';
      if ('Notification' in window && Notification.permission === 'default') {{
        Notification.requestPermission();
      }}
      startWakeLoop();
    }} else {{
      wakeBtn.classList.remove('active');
      wakeLabel.textContent = 'Wake Word';
      stopRec();
      setVisualState('');
      badgeText.textContent = 'Idle';
      transcriptEl.textContent = 'Wake phrase: "Hey Kiuee"';
    }}
  }});

  pttBtn.addEventListener('click', () => startOneShotCapture());
  orb.addEventListener('click', () => startOneShotCapture());
}})();
</script>
</body>
</html>
"""
