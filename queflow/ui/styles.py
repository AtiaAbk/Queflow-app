"""Minimal, precision dark design system for Queflow (Linear / Raycast inspired, emoji-free)."""

QUEFLOW_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background-color: #090a0f !important;
    color: #e4e4e7 !important;
}

.block-container {
    padding-top: 2rem !important;
    padding-bottom: 2.5rem !important;
    max-width: 860px !important;
}

/* Hide default Streamlit chrome clutter */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }

/* ── TOP WORKSPACE BAR ── */
.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 12px;
    padding: 0.75rem 1rem;
    background: #11131a;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    margin-bottom: 0.85rem;
}
.brand-group {
    display: flex;
    align-items: center;
    gap: 10px;
}
.brand-mark {
    width: 26px;
    height: 26px;
    border-radius: 6px;
    background: #181c28;
    border: 1px solid rgba(255, 255, 255, 0.12);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    color: #60a5fa;
}
.brand-name {
    font-size: 1.05rem;
    font-weight: 600;
    color: #f4f4f5;
    letter-spacing: -0.02em;
}
.version-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    color: #71717a;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.07);
    padding: 1px 6px;
    border-radius: 4px;
}
.status-group {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
}
.engine-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: #a1a1aa;
    background: #161923;
    border: 1px solid rgba(255, 255, 255, 0.07);
    padding: 3px 9px;
    border-radius: 6px;
}
.dot-live {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #10b981;
    display: inline-block;
}
.clock-mono {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #71717a;
}

/* ── ALERT STRIP ── */
.alert-strip {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    background: rgba(245, 158, 11, 0.07);
    border: 1px solid rgba(245, 158, 11, 0.25);
    border-radius: 8px;
    padding: 0.55rem 0.9rem;
    margin-bottom: 0.8rem;
    font-size: 0.8rem;
    color: #fcd34d;
}
.alert-strip .mono {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    color: #fde68a;
}

/* ── ASSISTANT RESPONSE BAR ── */
.reply-strip {
    display: flex;
    align-items: baseline;
    gap: 8px;
    background: #11131a;
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-left: 2px solid #60a5fa;
    border-radius: 8px;
    padding: 0.6rem 0.9rem;
    margin: 0.45rem 0 0.85rem 0;
    font-size: 0.82rem;
    color: #d4d4d8;
}
.reply-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    font-weight: 600;
    text-transform: uppercase;
    color: #60a5fa;
    letter-spacing: 0.04em;
    flex-shrink: 0;
}

/* ── KPI STRIP ── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.6rem;
    margin: 0.35rem 0 1rem 0;
}
.kpi-tile {
    background: #11131a;
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 9px;
    padding: 0.75rem 0.9rem;
    transition: border-color 0.15s ease;
}
.kpi-tile:hover {
    border-color: rgba(255, 255, 255, 0.15);
}
.kpi-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.35rem;
}
.kpi-label {
    font-size: 0.68rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #71717a;
}
.kpi-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
}
.dot-total   { background: #60a5fa; }
.dot-pending { background: #f59e0b; }
.dot-done    { background: #10b981; }
.dot-expired { background: #ef4444; }
.kpi-val {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.45rem;
    font-weight: 600;
    color: #f4f4f5;
    line-height: 1.1;
}

/* ── TASK ROWS ── */
.task-row {
    background: #11131a;
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 9px;
    padding: 0.7rem 0.95rem;
    transition: all 0.15s ease;
}
.task-row:hover {
    background: #151822;
    border-color: rgba(255, 255, 255, 0.14);
}
.task-line-1 {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
}
.state-indicator {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    flex-shrink: 0;
}
.ind-pending { background: #f59e0b; }
.ind-done    { background: #10b981; }
.ind-expired { background: #ef4444; }
.task-id-mono {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #52525b;
}
.task-title {
    font-size: 0.88rem;
    font-weight: 500;
    color: #f4f4f5;
}
.task-title.is-done {
    color: #71717a;
    text-decoration: line-through;
}
.tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.62rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    padding: 1px 6px;
    border-radius: 4px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #a1a1aa;
    background: rgba(255, 255, 255, 0.03);
}
.tag-urgent { color: #fca5a5; border-color: rgba(239, 68, 68, 0.35); background: rgba(239, 68, 68, 0.08); }
.tag-high   { color: #fcd34d; border-color: rgba(245, 158, 11, 0.35); background: rgba(245, 158, 11, 0.08); }
.tag-medium { color: #93c5fd; border-color: rgba(59, 130, 246, 0.28); background: rgba(59, 130, 246, 0.06); }
.tag-low    { color: #a1a1aa; }

.task-line-2 {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 4px;
    padding-left: 16px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: #71717a;
}
.countdown-pending { color: #fbbf24; }
.countdown-expired { color: #f87171; }
.countdown-done    { color: #34d399; }

/* ── STREAMLIT WIDGET REFINEMENTS ── */
[data-testid="stSidebar"] {
    background-color: #0c0e14 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.06) !important;
}
div.stButton > button,
div.stFormSubmitButton > button,
[data-testid="stPopover"] > div > button {
    background: #161923 !important;
    color: #e4e4e7 !important;
    border: 1px solid rgba(255, 255, 255, 0.09) !important;
    border-radius: 7px !important;
    font-size: 0.78rem !important;
    font-weight: 500 !important;
    padding: 0.38rem 0.75rem !important;
    transition: all 0.15s ease !important;
    box-shadow: none !important;
}
div.stButton > button:hover,
div.stFormSubmitButton > button:hover,
[data-testid="stPopover"] > div > button:hover {
    background: #1f2433 !important;
    border-color: rgba(255, 255, 255, 0.2) !important;
    color: #ffffff !important;
    transform: none !important;
}
div[data-testid="stForm"] {
    border: 1px solid rgba(255, 255, 255, 0.07) !important;
    background: #11131a !important;
    border-radius: 10px !important;
    padding: 0.6rem 0.75rem !important;
}
.empty-box {
    text-align: center;
    padding: 2.2rem 1rem;
    background: #11131a;
    border: 1px dashed rgba(255, 255, 255, 0.09);
    border-radius: 10px;
    color: #71717a;
    font-size: 0.82rem;
}
</style>
"""
