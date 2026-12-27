"""
Refined, airy, shadow-elevated UI system for Queflow v2.0.
No harsh border lines, no bulky oversized cards, soothing sapphire/mint/amber/coral palette.
Balanced two-column desktop workspace that stacks smoothly on mobile.
"""

QUEFLOW_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Sora:wght@600;700&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background: radial-gradient(circle at 10% 0%, #14254a 0%, #0d162c 46%, #0a1122 100%) !important;
    color: #eef2ff !important;
}

.block-container {
    padding: 2.5rem 1.35rem 1.8rem 1.35rem !important;
    max-width: 1180px !important;
}

#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
[data-testid="stAppDeployButton"] { display: none !important; }
header[data-testid="stHeader"] {
    background: transparent !important;
    height: 2.2rem !important;
}
hr { display: none !important; }

/* ── 1. SLIM COMPACT TOP HEADER ── */
.qf-topbar {
    background: linear-gradient(135deg, #132346 0%, #1a3161 100%);
    border-radius: 16px;
    padding: 11px 18px;
    margin-bottom: 14px;
    box-shadow: 0 10px 26px rgba(3, 8, 22, 0.45);
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
}
.qf-brand {
    display: flex;
    align-items: center;
    gap: 11px;
}
.qf-logo {
    width: 34px;
    height: 34px;
    border-radius: 11px;
    background: linear-gradient(135deg, #38bdf8, #34d399);
    color: #081529;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 6px 16px rgba(52, 211, 153, 0.28);
}
.qf-wordmark {
    font-family: 'Sora', sans-serif;
    font-size: 1.22rem;
    font-weight: 700;
    color: #ffffff;
    letter-spacing: -0.02em;
}
.qf-wordmark span {
    background: linear-gradient(90deg, #7dd3fc, #6ee7b7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.qf-top-meta {
    display: flex;
    align-items: center;
    gap: 10px;
}
.qf-clock {
    font-size: 0.78rem;
    font-weight: 600;
    color: #cbd5e1;
    background: rgba(9, 17, 36, 0.42);
    padding: 5px 11px;
    border-radius: 999px;
}
.qf-live {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.74rem;
    font-weight: 600;
    color: #6ee7b7;
    background: rgba(16, 185, 129, 0.16);
    padding: 5px 11px;
    border-radius: 999px;
}
.qf-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #34d399;
    box-shadow: 0 0 8px #34d399;
}

/* ── 2. SLIM HORIZONTAL STAT PILLS (Colorful, airy, non-bulky) ── */
.qf-stats {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-bottom: 12px;
}
.qf-stat {
    border-radius: 14px;
    padding: 10px 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    transition: transform 0.18s ease;
}
.qf-stat:hover { transform: translateY(-2px); }
.st-blue  { background: linear-gradient(135deg, #2563eb, #3b82f6); box-shadow: 0 8px 18px rgba(37, 99, 235, 0.28); }
.st-mint  { background: linear-gradient(135deg, #059669, #10b981); box-shadow: 0 8px 18px rgba(16, 185, 129, 0.26); }
.st-amber { background: linear-gradient(135deg, #d97706, #f59e0b); box-shadow: 0 8px 18px rgba(245, 158, 11, 0.25); }
.st-coral { background: linear-gradient(135deg, #e11d48, #f43f5e); box-shadow: 0 8px 18px rgba(244, 63, 94, 0.25); }

.qf-stat-lbl {
    font-size: 0.72rem;
    font-weight: 600;
    color: rgba(255, 255, 255, 0.88);
    letter-spacing: 0.02em;
}
.qf-stat-num {
    font-family: 'Sora', sans-serif;
    font-size: 1.32rem;
    font-weight: 700;
    color: #ffffff;
    line-height: 1;
}

/* ── 3. SOFT NEXT-UP REMINDER STRIP ── */
.qf-next-strip {
    background: linear-gradient(135deg, rgba(180, 83, 9, 0.28), rgba(146, 64, 14, 0.22));
    border-radius: 12px;
    padding: 8px 14px;
    margin-bottom: 12px;
    box-shadow: 0 6px 16px rgba(4, 10, 24, 0.35);
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 0.8rem;
    color: #fef3c7;
}
.qf-next-strip strong { color: #fde68a; }
.qf-next-time {
    font-size: 0.73rem;
    font-weight: 700;
    color: #fde68a;
    background: rgba(245, 158, 11, 0.2);
    padding: 2px 9px;
    border-radius: 999px;
}

/* ── 4. SLEEK TASK CARDS (Shadow separation, zero border lines, compact) ── */
.qf-task {
    background: #142240;
    border-radius: 14px;
    padding: 10px 14px;
    box-shadow: 0 6px 18px rgba(3, 9, 24, 0.42);
    display: flex;
    align-items: center;
    gap: 11px;
    transition: transform 0.15s ease, background 0.15s ease;
}
.qf-task:hover {
    background: #18294d;
    transform: translateY(-1px);
}
.qf-bar {
    width: 4px;
    height: 30px;
    border-radius: 99px;
    flex-shrink: 0;
}
.bar-pending { background: #fbbf24; }
.bar-done    { background: #34d399; }
.bar-expired { background: #fb7185; }

.qf-t-main { flex: 1; min-width: 0; }
.qf-t-title {
    font-size: 0.9rem;
    font-weight: 600;
    color: #f8fafc;
    display: flex;
    align-items: center;
    gap: 7px;
    flex-wrap: wrap;
}
.qf-t-title.done {
    color: #94a3b8;
    text-decoration: line-through;
}
.qf-tag {
    font-size: 0.64rem;
    font-weight: 700;
    text-transform: capitalize;
    padding: 1px 7px;
    border-radius: 999px;
}
.tag-urgent { background: rgba(244, 63, 94, 0.22); color: #fda4af; }
.tag-high   { background: rgba(245, 158, 11, 0.22); color: #fde68a; }
.tag-medium { background: rgba(59, 130, 246, 0.2); color: #93c5fd; }
.tag-low    { background: rgba(148, 163, 184, 0.16); color: #cbd5e1; }
.tag-cat    { background: rgba(45, 212, 191, 0.16); color: #99f6e4; }

.qf-t-sub {
    font-size: 0.74rem;
    color: #94a3b8;
    margin-top: 2px;
}
.qf-t-sub .due-pending { color: #fcd34d; font-weight: 600; }
.qf-t-sub .due-expired { color: #fda4af; font-weight: 600; }
.qf-t-sub .due-done    { color: #6ee7b7; font-weight: 600; }

.qf-empty {
    background: #13203b;
    border-radius: 14px;
    padding: 2rem 1rem;
    text-align: center;
    color: #94a3b8;
    font-size: 0.84rem;
    box-shadow: 0 6px 18px rgba(3, 9, 24, 0.35);
}

/* ── 5. RIGHT-PANE KIUEE CHATBOT SHELL ── */
.qf-chat-head {
    background: linear-gradient(135deg, #17274c 0%, #1c3260 100%);
    border-radius: 15px;
    padding: 10px 14px;
    margin-bottom: 8px;
    box-shadow: 0 8px 20px rgba(3, 8, 22, 0.42);
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.qf-chat-id {
    display: flex;
    align-items: center;
    gap: 10px;
}
.qf-avatar {
    width: 30px;
    height: 30px;
    border-radius: 10px;
    background: linear-gradient(135deg, #3b82f6, #2dd4bf);
    color: #081529;
    display: inline-flex;
    align-items: center;
    justify-content: center;
}
.qf-chat-name {
    font-family: 'Sora', sans-serif;
    font-size: 0.92rem;
    font-weight: 700;
    color: #f8fafc;
}
.qf-chat-sub {
    font-size: 0.7rem;
    color: #93c5fd;
}

.qf-msg-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding: 4px 2px;
}
.qf-bubble-row-user {
    display: flex;
    justify-content: flex-end;
}
.qf-bubble-row-bot {
    display: flex;
    justify-content: flex-start;
}
.qf-bubble-user {
    max-width: 84%;
    background: linear-gradient(135deg, #2563eb, #0ea5e9);
    color: #ffffff;
    border-radius: 14px 14px 4px 14px;
    padding: 8px 13px;
    font-size: 0.83rem;
    line-height: 1.4;
    box-shadow: 0 6px 14px rgba(37, 99, 235, 0.28);
}
.qf-bubble-bot {
    max-width: 86%;
    background: #172748;
    color: #e2e8f0;
    border-radius: 14px 14px 14px 4px;
    padding: 8px 13px;
    font-size: 0.83rem;
    line-height: 1.4;
    box-shadow: 0 6px 14px rgba(3, 8, 22, 0.36);
}
.qf-chat-empty {
    height: 220px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: #64748b;
    font-size: 0.82rem;
    text-align: center;
    gap: 6px;
}
.qf-chat-hint {
    font-size: 0.7rem;
    color: #64748b;
    text-align: center;
    margin-top: 2px;
}

/* ── 6. BORDERLESS SHADOW FORMS, INPUTS & TACTILE BUTTONS ── */
div[data-testid="stForm"] {
    background: #13203d !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 8px 10px !important;
    box-shadow: 0 8px 20px rgba(3, 9, 24, 0.4) !important;
}

div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div,
div[data-baseweb="base-input"] {
    background-color: #0d162c !important;
    border: none !important;
    border-radius: 10px !important;
    box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.32) !important;
}

.stTextInput > label,
.stDateInput > label,
.stTimeInput > label,
.stSelectbox > label,
.stNumberInput > label {
    color: #cbd5e1 !important;
    font-weight: 600 !important;
    font-size: 0.76rem !important;
}

/* Neutral sleek shadow buttons */
div.stButton > button,
[data-testid="stPopover"] > div > button {
    background: #1a2a4f !important;
    color: #e2e8f0 !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.76rem !important;
    min-height: 36px !important;
    padding: 0.3rem 0.45rem !important;
    white-space: nowrap !important;
    box-shadow: 0 4px 12px rgba(3, 9, 24, 0.35) !important;
    transition: transform 0.14s ease, filter 0.14s ease !important;
}
div.stButton > button:hover,
[data-testid="stPopover"] > div > button:hover {
    transform: translateY(-1px) !important;
    filter: brightness(1.12) !important;
}

/* Primary form submit buttons */
div.stFormSubmitButton > button {
    background: linear-gradient(135deg, #2563eb, #0ea5e9) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 0.78rem !important;
    min-height: 38px !important;
    padding: 0.3rem 0.65rem !important;
    white-space: nowrap !important;
    box-shadow: 0 6px 16px rgba(14, 165, 233, 0.32) !important;
}
div.stFormSubmitButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 20px rgba(37, 99, 235, 0.48) !important;
}

/* Subtle color-coded compact task row action buttons */
div[class*="st-key-dn"] button,
div[class*="st-key-sn"] button,
div[class*="st-key-dl"] button,
div[class*="st-key-un"] button,
div[class*="st-key-clr_chat"] button {
    padding: 0 2px !important;
    min-width: 0 !important;
}
div[class*="st-key-dn"] button p,
div[class*="st-key-sn"] button p,
div[class*="st-key-dl"] button p,
div[class*="st-key-un"] button p,
div[class*="st-key-clr_chat"] button p {
    white-space: nowrap !important;
    font-size: 0.72rem !important;
    line-height: 1 !important;
}
div[class*="st-key-dn"] button {
    background: linear-gradient(135deg, #10b981, #059669) !important;
    color: #ffffff !important;
    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.32) !important;
}
div[class*="st-key-sn"] button {
    background: rgba(245, 158, 11, 0.22) !important;
    color: #fde68a !important;
    box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2) !important;
}
div[class*="st-key-dl"] button {
    background: rgba(244, 63, 94, 0.22) !important;
    color: #fda4af !important;
    box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2) !important;
}

/* Filter pills — borderless shadows, clean blue active state (no red default!) */
[data-testid="stPills"] button,
[data-testid="stPills"] [role="radio"],
button[kind="pills"],
button[kind="pillsActive"] {
    border: none !important;
    outline: none !important;
    background: #162547 !important;
    color: #cbd5e1 !important;
    border-radius: 999px !important;
    padding: 0.26rem 0.68rem !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    white-space: nowrap !important;
    box-shadow: 0 4px 10px rgba(3, 8, 22, 0.32) !important;
}
[data-testid="stPills"] button[aria-pressed="true"],
button[kind="pillsActive"] {
    background: linear-gradient(135deg, #2563eb, #0ea5e9) !important;
    color: #ffffff !important;
    border: none !important;
    box-shadow: 0 6px 14px rgba(14, 165, 233, 0.38) !important;
}

/* Replace default Streamlit red tab underline with soothing cyan */
button[data-baseweb="tab"][aria-selected="true"] {
    color: #7dd3fc !important;
}
div[data-baseweb="tab-highlight"] {
    background-color: #38bdf8 !important;
}
div[data-baseweb="tab-border"] {
    background-color: rgba(148, 163, 184, 0.14) !important;
}

/* Scrollable chat panel — soft inset navy surface, ZERO border lines */
[data-testid="stVerticalBlock"][style*="border"],
div[data-testid="stVerticalBlockBorderWrapper"],
div[data-testid="stLayoutWrapper"] > div {
    border-color: transparent !important;
}
.st-key-chat_scroll_box {
    background: #111d38 !important;
    border: none !important;
    border-radius: 16px !important;
    padding: 10px 12px !important;
    box-shadow: inset 0 2px 12px rgba(0, 0, 0, 0.32) !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0e1932 0%, #0a1226 100%) !important;
    border-right: none !important;
    box-shadow: 8px 0 28px rgba(0, 0, 0, 0.42) !important;
}

/* Responsive mobile stacking */
@media (max-width: 820px) {
    .block-container { padding: 0.85rem 0.9rem 2rem 0.9rem !important; }
    .qf-stats { grid-template-columns: repeat(2, 1fr); }
}
</style>
"""
