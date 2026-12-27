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
