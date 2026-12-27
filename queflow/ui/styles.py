"""Custom CSS design system for the Queflow + Kiuee AI Streamlit Dashboard."""

QUEFLOW_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Sora', sans-serif !important;
}

/* ── HERO HEADER ── */
.app-header {
    background: linear-gradient(135deg, #0b1533 0%, #163366 52%, #0e1c42 100%);
    border-radius: 18px;
    padding: 1.7rem 2rem 1.45rem 2rem;
    margin-bottom: 1.15rem;
    box-shadow: 0 10px 36px rgba(0, 80, 200, 0.28);
    border: 1px solid rgba(100, 165, 255, 0.2);
}
.header-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.75rem;
}
.app-title {
    font-size: 2.35rem;
    font-weight: 800;
    color: #ffffff;
    margin: 0;
    letter-spacing: -0.5px;
}
.app-title span {
    background: linear-gradient(90deg, #4A9EFF, #64dcb4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.ai-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.74rem;
    font-weight: 700;
    color: #6ee7b7;
    background: rgba(16, 185, 129, 0.16);
    border: 1px solid rgba(52, 211, 153, 0.35);
    padding: 0.34rem 0.8rem;
    border-radius: 999px;
}
.app-tagline {
    font-size: 0.86rem;
    color: rgba(190, 216, 255, 0.76);
    margin: 0.35rem 0 0.95rem 0;
}
.meta-bar {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.6rem;
}
.current-time {
    display: inline-block;
    font-size: 0.92rem;
    font-weight: 600;
    color: #a8d4ff;
    background: rgba(74, 158, 255, 0.13);
    border: 1px solid rgba(74, 158, 255, 0.28);
    border-radius: 9px;
    padding: 0.32rem 0.85rem;
}
.wake-hint {
    display: inline-block;
    font-size: 0.8rem;
    font-weight: 600;
    color: #c4b5fd;
    background: rgba(139, 92, 246, 0.14);
    border: 1px solid rgba(167, 139, 250, 0.3);
    border-radius: 9px;
    padding: 0.32rem 0.85rem;
}

/* ── PENDING REMINDER ALERT BANNER ── */
.reminder-banner {
    background: linear-gradient(135deg, rgba(180, 83, 9, 0.24), rgba(146, 64, 14, 0.16));
    border: 1px solid rgba(251, 191, 36, 0.42);
    border-left: 4px solid #f59e0b;
    border-radius: 12px;
    padding: 0.85rem 1.1rem;
    margin-bottom: 1.1rem;
    color: #fef3c7;
    font-size: 0.86rem;
}
.reminder-banner strong {
    color: #fde68a;
}

/* ── SECTION HEADERS ── */
.section-header {
    font-size: 1.06rem;
    font-weight: 700;
    color: #d8e8ff;
    padding: 0.45rem 0 0.7rem 0;
    border-bottom: 1px solid rgba(74, 158, 255, 0.16);
    margin-bottom: 0.9rem;
}

/* ── KIUEE CHAT BUBBLES ── */
.kiuee-box {
    background: rgba(15, 27, 61, 0.55);
    border: 1px solid rgba(96, 165, 250, 0.2);
    border-radius: 14px;
    padding: 0.85rem 1rem;
    margin: 0.55rem 0 0.85rem 0;
}
.chat-user {
    font-size: 0.82rem;
    color: #93c5fd;
    margin-bottom: 0.25rem;
}
.chat-kiuee {
    font-size: 0.88rem;
    color: #f1f5f9;
    font-weight: 500;
    line-height: 1.45;
}

/* ── TASK CARDS ── */
.task-card {
    background: rgba(20, 40, 90, 0.36);
    border: 1px solid rgba(74, 158, 255, 0.15);
    border-radius: 12px;
    padding: 0.82rem 1.05rem;
    margin-bottom: 0.55rem;
}
.task-top {
    display: flex;
    align-items: center;
    gap: 0.45rem;
