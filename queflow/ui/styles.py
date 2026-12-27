"""
Eye-soothing, colorful, borderless shadow-elevated UI system for Queflow v2.0.
Designed as the natural desktop & mobile-ready evolution of the original Queflow aesthetic:
- Sora + Plus Jakarta Sans typography
- Zero harsh border lines — pure ambient shadow separation & tonal depth
- Soothing Sapphire, Mint Emerald, Honey Amber, and Soft Rose Coral palette
- Large, tactile, child-friendly interactive targets ready for desktop & mobile viewports
"""

QUEFLOW_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Sora:wght@600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background: radial-gradient(circle at 15% 0%, #132246 0%, #0c152b 48%, #091022 100%) !important;
    color: #eef2ff !important;
}

.block-container {
    padding-top: 1.8rem !important;
    padding-bottom: 3.5rem !important;
    max-width: 880px !important;
}

#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
hr { display: none !important; }

/* ── 1. HERO HEADER CARD (Upgraded signature Queflow header, borderless shadow depth) ── */
.qf-hero {
    background: linear-gradient(135deg, #13254c 0%, #1c3973 52%, #13264e 100%);
    border: none;
    border-radius: 24px;
    padding: 1.75rem 2rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 20px 44px rgba(4, 9, 24, 0.58), 0 4px 14px rgba(0, 0, 0, 0.25);
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 1.1rem;
}
.qf-brand-wrap {
    display: flex;
    align-items: center;
    gap: 16px;
}
.qf-logo-box {
    width: 54px;
    height: 54px;
    border-radius: 17px;
    background: linear-gradient(135deg, #38bdf8 0%, #34d399 100%);
    box-shadow: 0 10px 24px rgba(52, 211, 153, 0.35);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #09152b;
    flex-shrink: 0;
}
.qf-title {
    font-family: 'Sora', sans-serif;
    font-size: 2.05rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.03em;
    line-height: 1.1;
    margin: 0;
}
.qf-title span {
    background: linear-gradient(90deg, #60a5fa, #5eead4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.qf-sub {
    font-size: 0.88rem;
    font-weight: 500;
    color: #cbd5e1;
    margin-top: 4px;
}
.qf-meta-pills {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 8px;
}
.qf-clock-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(15, 23, 42, 0.42);
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.2);
    border-radius: 12px;
    padding: 7px 14px;
    font-size: 0.86rem;
    font-weight: 600;
    color: #e0f2fe;
}
.qf-engine-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: rgba(16, 185, 129, 0.16);
    border-radius: 999px;
    padding: 4px 12px;
    font-size: 0.74rem;
    font-weight: 700;
    color: #6ee7b7;
}
.qf-pulse-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #34d399;
    box-shadow: 0 0 10px #34d399;
}

/* ── 2. SECTION TITLES (Clean vector badge + readable title, no border lines) ── */
.qf-section-title {
    display: flex;
    align-items: center;
    gap: 10px;
    font-family: 'Sora', sans-serif;
    font-size: 1.08rem;
    font-weight: 700;
    color: #f1f5f9;
    margin: 1.45rem 0 0.8rem 0;
}
.qf-sec-icon {
    width: 30px;
    height: 30px;
    border-radius: 10px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.sec-blue   { background: rgba(59, 130, 246, 0.2); color: #60a5fa; }
.sec-mint   { background: rgba(16, 185, 129, 0.2); color: #34d399; }
.sec-amber  { background: rgba(245, 158, 11, 0.2); color: #fbbf24; }
.sec-violet { background: rgba(139, 92, 246, 0.22); color: #a78bfa; }

/* ── 3. SOFT REMINDER CALLOUT (Shadow card, no harsh border) ── */
.qf-reminder-card {
    background: linear-gradient(135deg, #2b2112 0%, #382812 100%);
    border-radius: 18px;
    padding: 14px 18px;
    margin-bottom: 0.75rem;
    box-shadow: 0 12px 28px rgba(4, 9, 24, 0.45);
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    color: #fef3c7;
    font-size: 0.88rem;
}
.qf-reminder-badge {
    background: rgba(251, 191, 36, 0.2);
    color: #fde68a;
    font-weight: 700;
    font-size: 0.76rem;
    padding: 4px 11px;
    border-radius: 999px;
}

/* ── 4. KIUEE REPLY BUBBLE (Soft elevated feedback) ── */
.qf-reply-card {
    background: linear-gradient(135deg, #152548 0%, #192c56 100%);
    border-radius: 16px;
    padding: 13px 18px;
    margin: 0.6rem 0 0.8rem 0;
    box-shadow: 0 10px 26px rgba(4, 10, 26, 0.45);
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 0.88rem;
    color: #e2e8f0;
}
.qf-reply-chip {
    background: linear-gradient(135deg, #3b82f6, #2dd4bf);
    color: #081226;
    font-family: 'Sora', sans-serif;
    font-size: 0.72rem;
    font-weight: 800;
    padding: 4px 10px;
    border-radius: 999px;
    flex-shrink: 0;
}

/* ── 5. SIGNATURE 4 COLORFUL EYE-SOOTHING KPI CARDS (Upgraded from original quaeflow.py) ── */
.qf-kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin: 0.4rem 0 1rem 0;
}
.qf-kpi-card {
    border: none;
    border-radius: 20px;
    padding: 1.2rem 1rem;
    position: relative;
    overflow: hidden;
    transition: transform 0.22s ease, box-shadow 0.22s ease;
}
.qf-kpi-card:hover {
    transform: translateY(-4px);
}
.qf-kpi-card::after {
    content: '';
    position: absolute;
    top: -22px;
    right: -22px;
    width: 78px;
    height: 78px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.12);
}
.kpi-blue {
    background: linear-gradient(135deg, #2563eb 0%, #3b82f6 100%);
    box-shadow: 0 14px 30px rgba(37, 99, 235, 0.38);
}
.kpi-mint {
    background: linear-gradient(135deg, #059669 0%, #10b981 100%);
    box-shadow: 0 14px 30px rgba(16, 185, 129, 0.36);
}
.kpi-amber {
    background: linear-gradient(135deg, #d97706 0%, #f59e0b 100%);
    box-shadow: 0 14px 30px rgba(245, 158, 11, 0.35);
}
.kpi-coral {
    background: linear-gradient(135deg, #e11d48 0%, #f43f5e 100%);
    box-shadow: 0 14px 30px rgba(244, 63, 94, 0.35);
}
.qf-kpi-icon {
    width: 34px;
    height: 34px;
    border-radius: 11px;
    background: rgba(255, 255, 255, 0.2);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #ffffff;
    margin-bottom: 10px;
}
.qf-kpi-label {
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: rgba(255, 255, 255, 0.86);
    margin-bottom: 2px;
}
.qf-kpi-val {
    font-family: 'Sora', sans-serif;
    font-size: 2.05rem;
    font-weight: 800;
    color: #ffffff;
    line-height: 1.05;
}

/* ── 6. ELEVATED SHADOW TASK CARDS (No border lines!) ── */
.qf-task-card {
    background: linear-gradient(135deg, #142242 0%, #18284c 100%);
    border: none;
    border-radius: 18px;
    padding: 15px 18px;
    margin-bottom: 6px;
    box-shadow: 0 12px 28px rgba(4, 10, 26, 0.46), 0 2px 6px rgba(0, 0, 0, 0.2);
    display: flex;
    align-items: center;
    gap: 14px;
    transition: transform 0.18s ease, box-shadow 0.18s ease;
}
.qf-task-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 16px 34px rgba(4, 10, 26, 0.6);
}
.qf-accent-bar {
    width: 6px;
    align-self: stretch;
    border-radius: 99px;
    flex-shrink: 0;
}
.bar-pending { background: linear-gradient(180deg, #fbbf24, #f59e0b); }
.bar-done    { background: linear-gradient(180deg, #34d399, #10b981); }
.bar-expired { background: linear-gradient(180deg, #fb7185, #e11d48); }

.qf-task-body { flex: 1; min-width: 0; }
.qf-task-top {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 5px;
}
.qf-task-title {
    font-family: 'Sora', sans-serif;
    font-size: 0.98rem;
    font-weight: 700;
    color: #f8fafc;
}
.qf-task-title.done-text {
    color: #94a3b8;
    text-decoration: line-through;
}
.qf-chip {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: capitalize;
    padding: 3px 10px;
    border-radius: 999px;
}
.chip-urgent { background: rgba(244, 63, 94, 0.2); color: #fda4af; }
.chip-high   { background: rgba(245, 158, 11, 0.2); color: #fde68a; }
.chip-medium { background: rgba(59, 130, 246, 0.2); color: #93c5fd; }
.chip-low    { background: rgba(148, 163, 184, 0.18); color: #cbd5e1; }
.chip-cat    { background: rgba(45, 212, 191, 0.16); color: #99f6e4; }

.qf-status-pill {
    font-size: 0.72rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
}
.st-pending { background: rgba(245, 158, 11, 0.18); color: #fcd34d; }
.st-done    { background: rgba(16, 185, 129, 0.18); color: #6ee7b7; }
.st-expired { background: rgba(244, 63, 94, 0.18); color: #fda4af; }

.qf-task-meta {
    font-size: 0.79rem;
    color: #94a3b8;
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
}
.qf-task-meta strong { color: #cbd5e1; font-weight: 600; }

.qf-empty-state {
    background: linear-gradient(135deg, #13203d 0%, #162647 100%);
    border-radius: 20px;
    padding: 2.2rem 1.5rem;
    text-align: center;
    box-shadow: 0 12px 28px rgba(4, 10, 26, 0.42);
    color: #94a3b8;
    font-size: 0.92rem;
}

/* ── 7. BORDERLESS SHADOW-ELEVATED STREAMLIT FORMS, INPUTS & TACTILE BUTTONS ── */
div[data-testid="stForm"] {
    background: linear-gradient(135deg, #132140 0%, #17274c 100%) !important;
    border: none !important;
    border-radius: 22px !important;
    padding: 1.25rem 1.35rem !important;
    box-shadow: 0 16px 36px rgba(4, 10, 26, 0.5), 0 3px 10px rgba(0, 0, 0, 0.22) !important;
}

/* Remove harsh borders on text/date/time/select inputs */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div,
div[data-baseweb="base-input"] {
    background-color: #0d172e !important;
    border: none !important;
    border-radius: 13px !important;
    box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.35) !important;
}

.stTextInput > label,
.stDateInput > label,
.stTimeInput > label,
.stSelectbox > label,
.stNumberInput > label {
    color: #bfdbfe !important;
    font-weight: 600 !important;
    font-size: 0.82rem !important;
}

/* Default buttons: soft tactile shadow pills, zero borders */
div.stButton > button {
    background: linear-gradient(135deg, #1d315c, #17274a) !important;
    color: #f1f5f9 !important;
    border: none !important;
    border-radius: 13px !important;
    font-weight: 700 !important;
    font-size: 0.83rem !important;
    min-height: 42px !important;
    padding: 0.48rem 0.95rem !important;
    box-shadow: 0 6px 16px rgba(4, 10, 26, 0.42) !important;
    transition: transform 0.18s ease, box-shadow 0.18s ease, filter 0.18s ease !important;
}
div.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 10px 22px rgba(15, 23, 42, 0.6) !important;
    filter: brightness(1.1) !important;
}

/* Primary Submit Buttons (Add Task / Ask Kiuee): vibrant soothing sapphire-cyan */
div.stFormSubmitButton > button,
button[kind="primary"] {
    background: linear-gradient(135deg, #2563eb 0%, #0ea5e9 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 14px !important;
    font-weight: 700 !important;
    font-size: 0.9rem !important;
    min-height: 44px !important;
    box-shadow: 0 8px 22px rgba(14, 165, 233, 0.38) !important;
    transition: transform 0.18s ease, box-shadow 0.18s ease !important;
}
div.stFormSubmitButton > button:hover,
button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 12px 28px rgba(37, 99, 235, 0.55) !important;
}

/* Color-coded tactile task action buttons (Mint Done, Warm Snooze, Coral Delete) */
div[class*="st-key-dn"] div.stButton > button,
div[class*="st-key-dn"] button {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
    color: #ffffff !important;
    box-shadow: 0 8px 18px rgba(16, 185, 129, 0.36) !important;
}
div[class*="st-key-sn"] div.stButton > button,
div[class*="st-key-sn"] button {
    background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%) !important;
    color: #ffffff !important;
    box-shadow: 0 8px 18px rgba(245, 158, 11, 0.32) !important;
}
div[class*="st-key-dl"] div.stButton > button,
div[class*="st-key-dl"] button {
    background: linear-gradient(135deg, #f43f5e 0%, #e11d48 100%) !important;
    color: #ffffff !important;
    box-shadow: 0 8px 18px rgba(244, 63, 94, 0.34) !important;
}

/* Borderless shadow-separated filter pills */
[data-testid="stPills"] button,
[data-baseweb="tag"] {
    border: none !important;
    background: #16274c !important;
    color: #dbeafe !important;
    border-radius: 12px !important;
    padding: 0.42rem 1rem !important;
    font-weight: 600 !important;
    box-shadow: 0 6px 16px rgba(4, 10, 26, 0.42) !important;
}
[data-testid="stPills"] button[aria-pressed="true"] {
    background: linear-gradient(135deg, #2563eb, #0ea5e9) !important;
    color: #ffffff !important;
    box-shadow: 0 8px 20px rgba(14, 165, 233, 0.45) !important;
}

/* Sidebar styling without border line */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0e1932 0%, #0a1226 100%) !important;
    border-right: none !important;
    box-shadow: 10px 0 32px rgba(0, 0, 0, 0.45) !important;
}

/* Mobile-ready responsive breakpoints */
@media (max-width: 680px) {
    .qf-kpi-grid {
        grid-template-columns: repeat(2, 1fr);
    }
    .qf-hero {
        padding: 1.3rem 1.25rem;
    }
    .qf-meta-pills {
        align-items: flex-start;
    }
}
</style>
"""
