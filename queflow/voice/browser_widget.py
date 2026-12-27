"""Sleek Spacebar push-to-talk, click-mic, wake-word & auto-TTS voice bridge for Kiuee."""

from __future__ import annotations

import json


def build_kiuee_voice_bridge_html(
    latest_log_id: int = 0,
    latest_reply: str = "",
    tts_enabled: bool = True,
    stt_lang: str = "en-US",
) -> str:
    """
    Compact 48px voice bar rendered inside the Kiuee Chat panel.
    Attaches a deduplicated global Spacebar listener on window.parent.document:
      - Ignored when focused inside any input/textarea/select/contenteditable
      - Hold Space (>=320ms) to talk and release to auto-send
      - Quick tap Space (<320ms) toggles single-utterance listening (stops on silence)
    Automatically speaks every newly logged Kiuee reply via SpeechSynthesis.
    """
    reply_json = json.dumps(latest_reply or "")
    lang_json = json.dumps(stt_lang or "en-US")
    tts_flag = "true" if tts_enabled else "false"
    log_id = int(latest_log_id or 0)

    return f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: transparent;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    color: #e2e8f0;
    overflow: hidden;
    padding: 2px 1px 4px 1px;
  }}
  .vbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    background: #101b33;
    border-radius: 13px;
    padding: 7px 10px;
    box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.28);
    transition: background 0.2s ease, box-shadow 0.2s ease;
  }}
  .vbar.listening {{
    background: #112a3d;
    box-shadow: inset 0 0 0 1px rgba(45, 212, 191, 0.45), 0 0 14px rgba(45, 212, 191, 0.22);
  }}
  .vbar.armed {{
    background: #172347;
    box-shadow: inset 0 0 0 1px rgba(96, 165, 250, 0.4);
  }}
  .left {{
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
    flex: 1;
  }}
  .mic-btn {{
    width: 32px;
    height: 32px;
    border: none;
    border-radius: 10px;
    background: linear-gradient(135deg, #2563eb, #0ea5e9);
    color: #ffffff;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    flex-shrink: 0;
    box-shadow: 0 4px 12px rgba(14, 165, 233, 0.35);
    transition: transform 0.15s ease, background 0.15s ease;
  }}
  .mic-btn:hover {{ transform: translateY(-1px); }}
  .mic-btn.listening {{
    background: linear-gradient(135deg, #10b981, #2dd4bf);
    box-shadow: 0 4px 14px rgba(16, 185, 129, 0.5);
  }}
  .status-txt {{
    font-size: 0.77rem;
    font-weight: 500;
    color: #94a3b8;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .status-txt strong {{ color: #e2e8f0; font-weight: 600; }}
  .kbd {{
    display: inline-block;
    font-size: 0.67rem;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 5px;
    background: rgba(148, 163, 184, 0.16);
    color: #cbd5e1;
    margin: 0 2px;
    letter-spacing: 0.02em;
  }}
  .wave {{
    display: none;
    align-items: center;
    gap: 2px;
    height: 14px;
    margin-right: 4px;
    flex-shrink: 0;
  }}
  .vbar.listening .wave {{ display: flex; }}
  .wave span {{
    width: 3px;
    height: 6px;
    border-radius: 99px;
    background: #34d399;
    animation: eq 0.8s ease-in-out infinite;
  }}
  .wave span:nth-child(2) {{ animation-delay: 0.15s; }}
  .wave span:nth-child(3) {{ animation-delay: 0.3s; }}
  .wave span:nth-child(4) {{ animation-delay: 0.45s; }}
  @keyframes eq {{
    0%, 100% {{ height: 4px; opacity: 0.6; }}
    50% {{ height: 14px; opacity: 1; }}
  }}
  .wake-btn {{
    border: none;
    border-radius: 9px;
    padding: 6px 10px;
    font-family: inherit;
    font-size: 0.7rem;
    font-weight: 600;
    color: #94a3b8;
    background: rgba(148, 163, 184, 0.1);
    cursor: pointer;
    flex-shrink: 0;
    transition: all 0.15s ease;
  }}
  .wake-btn:hover {{
    color: #f1f5f9;
    background: rgba(148, 163, 184, 0.18);
  }}
  .wake-btn.on {{
    color: #a7f3d0;
    background: rgba(16, 185, 129, 0.22);
  }}
  svg {{ display: block; }}
</style>
</head>
<body>
<div id="vbar" class="vbar">
  <div class="left">
    <button id="micBtn" class="mic-btn" type="button" title="Click or press Space to talk">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/>
        <path d="M19 10v2a7 7 0 0 1-14 0v-2"/>
        <line x1="12" x2="12" y1="19" y2="22"/>
      </svg>
    </button>
    <div class="wave"><span></span><span></span><span></span><span></span></div>
    <div id="statusTxt" class="status-txt">Press <span class="kbd">Space</span> to talk</div>
  </div>
  <button id="wakeBtn" class="wake-btn" type="button" title="Toggle Hey Kiuee wake word">Wake: Off</button>
</div>

<script>
(function() {{
  const P = window.parent;
  const PDoc = P.document;
  const SpeechRec = P.SpeechRecognition || P.webkitSpeechRecognition || window.SpeechRecognition || window.webkitSpeechRecognition;

  const LATEST_ID = {log_id};
  const LATEST_REPLY = {reply_json};
  const TTS_ENABLED = {tts_flag};
  const STT_LANG = {lang_json};

  const vbar = document.getElementById('vbar');
  const micBtn = document.getElementById('micBtn');
  const statusTxt = document.getElementById('statusTxt');
  const wakeBtn = document.getElementById('wakeBtn');

  // Initialize persistent shared controller on parent window so reruns never duplicate key listeners
  if (!P.__kiueeVoice) {{
    P.__kiueeVoice = {{
      rec: null,
      listening: false,
      wakeMode: false,
      awaitingFollowup: false,
      spaceDownAt: 0,
      spaceActive: false,
      transcript: '',
      sent: false,
      lang: STT_LANG,
      ttsEnabled: TTS_ENABLED,
      onKeyDown: null,
      onKeyUp: null,
      uiSync: null,
    }};
  }}
  const state = P.__kiueeVoice;
  state.lang = STT_LANG;
  state.ttsEnabled = TTS_ENABLED;

  // Ensure floating Spacebar HUD pill exists in parent document (visible from anywhere on page)
  let hud = PDoc.getElementById('kiuee-space-hud');
  if (!hud) {{
    hud = PDoc.createElement('div');
    hud.id = 'kiuee-space-hud';
    hud.style.cssText = [
      'position:fixed',
      'left:50%',
      'bottom:22px',
      'transform:translateX(-50%) translateY(16px)',
      'opacity:0',
      'pointer-events:none',
      'z-index:99999',
      'padding:10px 18px',
      'border-radius:999px',
      'background:rgba(13, 24, 48, 0.96)',
      'color:#f1f5f9',
      'font-family:"Plus Jakarta Sans", -apple-system, sans-serif',
      'font-size:13px',
      'font-weight:600',
      'box-shadow:0 16px 36px rgba(0,0,0,0.48), 0 0 0 1px rgba(45,212,191,0.4)',
      'display:flex',
      'align-items:center',
      'gap:9px',
      'transition:opacity 0.18s ease, transform 0.18s ease',
      'max-width:85vw',
      'white-space:nowrap',
      'overflow:hidden',
      'text-overflow:ellipsis',
    ].join(';');
    PDoc.body.appendChild(hud);
  }}

  function showHud(text, accentColor) {{
    hud.innerHTML = '<span style="width:9px;height:9px;border-radius:50%;background:' + (accentColor || '#34d399') + ';flex-shrink:0;"></span><span>' + text.replace(/</g, '&lt;') + '</span>';
    hud.style.opacity = '1';
    hud.style.transform = 'translateX(-50%) translateY(0)';
  }}
  function hideHud() {{
    hud.style.opacity = '0';
    hud.style.transform = 'translateX(-50%) translateY(16px)';
  }}

  function pickNaturalVoice(synth) {{
    const voices = synth.getVoices ? synth.getVoices() : [];
    if (!voices.length) return null;
    const isBn = state.lang.toLowerCase().startsWith('bn');
    if (isBn) {{
      return voices.find(v => v.lang.toLowerCase().startsWith('bn')) || null;
    }}
    const preferred = ['Samantha', 'Google US English', 'Karen', 'Daniel', 'Moira', 'Ava', 'Allison'];
    for (const name of preferred) {{
      const match = voices.find(v => v.name.includes(name));
      if (match) return match;
    }}
    return voices.find(v => v.lang.toLowerCase().startsWith('en')) || voices[0];
  }}

  function speakText(text) {{
    if (!state.ttsEnabled || !text || !('speechSynthesis' in P)) return;
    try {{
      const synth = P.speechSynthesis;
      synth.cancel();
      const clean = text.replace(/[*_`~#>]+/g, ' ').replace(/\\s+/g, ' ').trim();
      if (!clean) return;
      const u = new P.SpeechSynthesisUtterance(clean);
      const voice = pickNaturalVoice(synth);
      if (voice) u.voice = voice;
      u.rate = 1.02;
      u.pitch = 1.0;
      synth.speak(u);
    }} catch (e) {{}}
  }}
  P.__kiueeSpeak = speakText;

  // Speak ONLY new replies generated after this tab loaded
  const initKey = 'kiuee_seen_log_id';
  const storedRaw = P.sessionStorage.getItem(initKey);
  if (storedRaw === null) {{
    P.sessionStorage.setItem(initKey, String(LATEST_ID));
  }} else {{
    const seenId = parseInt(storedRaw, 10) || 0;
    if (LATEST_ID > seenId) {{
      P.sessionStorage.setItem(initKey, String(LATEST_ID));
      if (LATEST_REPLY && TTS_ENABLED) {{
        setTimeout(() => speakText(LATEST_REPLY), 120);
      }}
    }}
  }}

  function submitToChat(commandText) {{
    const finalCmd = (commandText || '').trim();
    if (!finalCmd) return;
    showHud('Sent: ' + finalCmd, '#60a5fa');
    setTimeout(hideHud, 1200);
    if (state.uiSync) state.uiSync('sending', finalCmd);

    try {{
      const inputs = PDoc.querySelectorAll('input[type="text"], textarea');
      let target = null;
      for (const el of inputs) {{
        const ph = (el.getAttribute('placeholder') || '').toLowerCase();
        const aria = (el.getAttribute('aria-label') || '').toLowerCase();
        if (ph.includes('message kiuee') || aria.includes('message kiuee')) {{
          target = el;
          break;
        }}
      }}
      if (!target) return;

      const proto = target.tagName.toLowerCase() === 'textarea'
        ? P.HTMLTextAreaElement.prototype
        : P.HTMLInputElement.prototype;
      const setter = Object.getOwnPropertyDescriptor(proto, 'value').set;
      setter.call(target, finalCmd);
      target.dispatchEvent(new Event('input', {{ bubbles: true }}));
      target.dispatchEvent(new Event('change', {{ bubbles: true }}));

      setTimeout(() => {{
        const form = target.closest('form');
        if (form) {{
          const btn = form.querySelector('button[kind="primaryFormSubmit"], button[type="submit"], button');
          if (btn) {{ btn.click(); return; }}
        }}
        const btns = PDoc.querySelectorAll('button');
        for (const b of btns) {{
          if ((b.innerText || '').trim().toLowerCase() === 'send') {{
            b.click();
            return;
          }}
        }}
        target.dispatchEvent(new KeyboardEvent('keydown', {{ key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true }}));
      }}, 80);
    }} catch (err) {{}}
  }}

  function stopRecOnly() {{
    if (state.rec) {{
      try {{
        state.rec.onend = null;
        state.rec.onerror = null;
        state.rec.stop();
      }} catch (e) {{}}
      state.rec = null;
    }}
  }}

  function startSingleListen(fromSpace) {{
    if (!SpeechRec) {{
      showHud('Voice API unavailable in this browser', '#f43f5e');
      setTimeout(hideHud, 2200);
      return;
    }}
    // Unlock speech synthesis on user gesture
    try {{ if ('speechSynthesis' in P) P.speechSynthesis.cancel(); }} catch (e) {{}}

    stopRecOnly();
    const rec = new SpeechRec();
    rec.lang = state.lang;
    rec.interimResults = true;
    rec.continuous = false;
    state.rec = rec;
    state.listening = true;
    state.transcript = '';
    state.sent = false;

    const hint = fromSpace ? 'Listening… release or tap Space' : 'Listening… speak now';
    showHud(hint, '#34d399');
    if (state.uiSync) state.uiSync('listening', hint);

    rec.onresult = (event) => {{
      let full = '';
      let hasFinal = false;
      for (let i = 0; i < event.results.length; i++) {{
        full += event.results[i][0].transcript;
        if (event.results[i].isFinal) hasFinal = true;
      }}
      state.transcript = full.trim();
      if (state.transcript) {{
        showHud('"' + state.transcript + '"', '#34d399');
        if (state.uiSync) state.uiSync('listening', state.transcript);
      }}
      if (hasFinal && state.transcript && !state.spaceActive) {{
        state.sent = true;
        submitToChat(state.transcript);
      }}
    }};

    rec.onerror = (ev) => {{
      state.listening = false;
      if (ev && ev.error === 'not-allowed') {{
        showHud('Allow microphone access to talk', '#f43f5e');
        setTimeout(hideHud, 2600);
      }} else {{
        hideHud();
      }}
      if (state.wakeMode) {{
        startWakeLoop();
      }} else if (state.uiSync) {{
        state.uiSync('idle', '');
      }}
    }};

    rec.onend = () => {{
      state.listening = false;
      const pendingText = state.transcript;
      state.transcript = '';
      if (!state.sent && pendingText) {{
        state.sent = true;
        submitToChat(pendingText);
      }} else if (!state.sent) {{
        hideHud();
      }}
      if (state.wakeMode) {{
        startWakeLoop();
      }} else if (state.uiSync) {{
        state.uiSync('idle', '');
      }}
    }};

    try {{
      rec.start();
    }} catch (e) {{
      state.listening = false;
      hideHud();
    }}
  }}

  function finishListenAndSend() {{
    if (!state.rec) return;
    try {{
      state.rec.stop();
    }} catch (e) {{
      state.listening = false;
      if (state.transcript && !state.sent) {{
        state.sent = true;
        submitToChat(state.transcript);
      }}
    }}
  }}

  const WAKE_RE = /\\b(hey\\s+kiuee|hi\\s+kiuee|hello\\s+kiuee|ok\\s+kiuee|hey\\s+queue|hey\\s+cue|hey\\s+quee|hey\\s+kiwi|hey\\s+kiui|hey\\s+queflow|hey\\s+cueflow|kiuee)\\b[,:!?\\s]*(.*)/i;

  function startWakeLoop() {{
    if (!SpeechRec || !state.wakeMode) return;
    stopRecOnly();
    const rec = new SpeechRec();
    rec.lang = state.lang;
    rec.interimResults = false;
    rec.continuous = true;
    state.rec = rec;
    state.listening = false;
    if (state.uiSync) state.uiSync('armed', 'Listening for "Hey Kiuee"');

    rec.onresult = (event) => {{
      const latest = event.results[event.results.length - 1];
      if (!latest || !latest.isFinal) return;
      const phrase = (latest[0].transcript || '').trim();
      if (!phrase) return;

      if (state.awaitingFollowup) {{
        state.awaitingFollowup = false;
        submitToChat('Hey Kiuee ' + phrase);
        return;
      }}
      const m = phrase.match(WAKE_RE);
      if (m) {{
        const tail = (m[2] || '').trim();
        if (tail.length > 1) {{
          submitToChat('Hey Kiuee ' + tail);
        }} else {{
          state.awaitingFollowup = true;
          showHud('Yes? Go ahead…', '#34d399');
          speakText('Yes?');
        }}
      }}
    }};

    rec.onend = () => {{
      if (state.wakeMode && !state.listening) {{
        setTimeout(() => {{
          if (state.wakeMode && !state.listening) startWakeLoop();
        }}, 300);
      }}
    }};

    try {{ rec.start(); }} catch (e) {{}}
  }}

  // Sync local iframe visuals with shared state
  function syncUi(mode, text) {{
    if (mode === 'listening') {{
      vbar.className = 'vbar listening';
      micBtn.className = 'mic-btn listening';
      statusTxt.innerHTML = text ? '<strong>' + text.replace(/</g, '&lt;') + '</strong>' : '<strong>Listening…</strong>';
    }} else if (mode === 'sending') {{
      vbar.className = 'vbar';
      micBtn.className = 'mic-btn';
      statusTxt.innerHTML = 'Sending…';
    }} else if (mode === 'armed' || state.wakeMode) {{
      vbar.className = 'vbar armed';
      micBtn.className = 'mic-btn';
      statusTxt.innerHTML = 'Say <strong>"Hey Kiuee"</strong> or <span class="kbd">Space</span>';
    }} else {{
      vbar.className = 'vbar';
      micBtn.className = 'mic-btn';
      statusTxt.innerHTML = SpeechRec
        ? 'Press <span class="kbd">Space</span> to talk'
        : 'Voice unavailable in browser';
    }}
    wakeBtn.className = 'wake-btn' + (state.wakeMode ? ' on' : '');
    wakeBtn.textContent = state.wakeMode ? 'Wake: On' : 'Wake: Off';
  }}
  state.uiSync = syncUi;
  syncUi(state.listening ? 'listening' : (state.wakeMode ? 'armed' : 'idle'), state.transcript);

  // Replace previous parent keyboard listeners cleanly
  if (state.onKeyDown) PDoc.removeEventListener('keydown', state.onKeyDown, true);
  if (state.onKeyUp) PDoc.removeEventListener('keyup', state.onKeyUp, true);

  function isTypingTarget(el) {{
    if (!el) return false;
    const tag = (el.tagName || '').toUpperCase();
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return true;
    if (el.isContentEditable) return true;
    if (el.getAttribute && el.getAttribute('role') === 'textbox') return true;
    return false;
  }}

  state.onKeyDown = (e) => {{
    if (e.code !== 'Space' || e.repeat || e.metaKey || e.ctrlKey || e.altKey) return;
    if (isTypingTarget(PDoc.activeElement) || isTypingTarget(e.target)) return;
    e.preventDefault();
    e.stopPropagation();

    state.spaceActive = true;
    state.spaceDownAt = Date.now();
    if (state.listening) {{
      // Quick second tap stops & sends
      finishListenAndSend();
      state.spaceActive = false;
    }} else {{
      startSingleListen(true);
    }}
  }};

  state.onKeyUp = (e) => {{
    if (e.code !== 'Space' || !state.spaceActive) return;
    e.preventDefault();
    state.spaceActive = false;
    const heldMs = Date.now() - state.spaceDownAt;
    // If held >= 320ms, release stops & sends (hold-to-talk)
    // If tapped < 320ms, keep listening until user stops speaking or taps Space again!
    if (heldMs >= 320 && state.listening) {{
      setTimeout(() => finishListenAndSend(), 180);
    }}
  }};

  PDoc.addEventListener('keydown', state.onKeyDown, true);
  PDoc.addEventListener('keyup', state.onKeyUp, true);

  micBtn.addEventListener('click', () => {{
    if (state.listening) {{
      finishListenAndSend();
    }} else {{
      startSingleListen(false);
    }}
  }});

  wakeBtn.addEventListener('click', () => {{
    state.wakeMode = !state.wakeMode;
    state.awaitingFollowup = false;
    if (state.wakeMode) {{
      if ('Notification' in P && P.Notification.permission === 'default') {{
        P.Notification.requestPermission();
      }}
      startWakeLoop();
    }} else {{
      stopRecOnly();
    }}
    syncUi(state.wakeMode ? 'armed' : 'idle', '');
  }});
}})();
</script>
</body>
</html>
"""
