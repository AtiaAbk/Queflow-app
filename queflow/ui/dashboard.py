"""
Queflow v2.0 — Sleek, airy, shadow-elevated 2-column Desktop & Mobile-Ready Dashboard
with a dedicated live Kiuee Chatbot and Spacebar push-to-talk + spoken voice replies.
"""

from __future__ import annotations

import html
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from queflow.agent.orchestrator import KiueeAgent
from queflow.config import CATEGORIES, PRIORITIES, load_config
from queflow.db import TaskRepository
from queflow.models import TaskItem, now_local
from queflow.notifications.notifier import DesktopNotifier
from queflow.notifications.scheduler import ensure_background_daemon
from queflow.ui.styles import QUEFLOW_CSS
from queflow.voice.browser_widget import build_kiuee_voice_bridge_html
from queflow.voice.tts import VoiceSpeaker


SVG_BOLT = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>'
)
SVG_CHAT_AVATAR = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>'
)


@st.cache_resource
def _init_background_services(db_path: str):
    cfg = load_config(db_path=db_path)
    return ensure_background_daemon(cfg)


def render_queflow_app(db_path: Optional[str] = None) -> None:
    """Render the sleek Queflow Desktop & Voice Chatbot workspace."""
    st.set_page_config(
        page_title="Queflow",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.markdown(QUEFLOW_CSS, unsafe_allow_html=True)

    cfg = load_config(db_path=db_path)
    repo = TaskRepository(cfg.db_path)
    daemon = _init_background_services(cfg.db_path)

    # Session defaults
    if "kiuee_provider" not in st.session_state:
        st.session_state.kiuee_provider = cfg.llm_provider
    if "kiuee_stt_lang" not in st.session_state:
        st.session_state.kiuee_stt_lang = "en-US"
    if "kiuee_tts" not in st.session_state:
        st.session_state.kiuee_tts = True
    if "kiuee_desktop_tts" not in st.session_state:
        st.session_state.kiuee_desktop_tts = False
    if "kiuee_os_notif" not in st.session_state:
        st.session_state.kiuee_os_notif = cfg.notifications_enabled
    if "startup_checked" not in st.session_state:
        st.session_state.startup_checked = True
        new_alerts = daemon.check_once(include_pending_digest=True, os_alert=cfg.notifications_enabled)
        for alert in new_alerts[:2]:
            st.toast(f"{alert.title}: {alert.message}")

    cfg.llm_provider = st.session_state.kiuee_provider
    cfg.stt_language = st.session_state.kiuee_stt_lang
    cfg.tts_enabled = st.session_state.kiuee_tts
    cfg.notifications_enabled = st.session_state.kiuee_os_notif
    daemon.config.notifications_enabled = cfg.notifications_enabled
    daemon.config.tts_enabled = cfg.tts_enabled

    agent = KiueeAgent(repo=repo, config=cfg)
    notifier = DesktopNotifier(repo=repo, config=cfg)
    desktop_speaker = VoiceSpeaker(enabled=st.session_state.kiuee_desktop_tts)

    _render_sidebar(repo, agent, notifier)

    ref = now_local()
    metrics = repo.get_metrics(ref)
    total = int(metrics["total"])
    done_cnt = int(metrics["done"])
    pending_cnt = int(metrics["pending"])
    expired_cnt = int(metrics["expired"])

    # ── SLIM TOP HEADER ──
    engine_label = html.escape(agent.llm.active_provider_label())
    st.markdown(
        f"""
        <div class="qf-topbar">
            <div class="qf-brand">
                <span class="qf-logo">{SVG_BOLT}</span>
                <span class="qf-wordmark"><span>Queflow</span></span>
            </div>
            <div class="qf-top-meta">
                <span class="qf-clock">{ref.strftime("%b %d  ·  %I:%M %p").lstrip("0")}</span>
                <span class="qf-live"><span class="qf-dot"></span>{engine_label}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── BALANCED 2-COLUMN DESKTOP WORKSPACE ──
    left_col, right_col = st.columns([1.48, 1.0], gap="large")

    with left_col:
        _render_tasks_pane(repo, ref, total, done_cnt, pending_cnt, expired_cnt, metrics)

    with right_col:
        _render_kiuee_chat_pane(repo, agent, desktop_speaker)


def _render_tasks_pane(
    repo: TaskRepository,
    ref: datetime,
    total: int,
    done_cnt: int,
    pending_cnt: int,
    expired_cnt: int,
    metrics: dict,
) -> None:
    # Compact colorful horizontal stat strip
    st.markdown(
        f"""
        <div class="qf-stats">
            <div class="qf-stat st-blue"><span class="qf-stat-lbl">Total</span><span class="qf-stat-num">{total}</span></div>
            <div class="qf-stat st-mint"><span class="qf-stat-lbl">Done</span><span class="qf-stat-num">{done_cnt}</span></div>
            <div class="qf-stat st-amber"><span class="qf-stat-lbl">Pending</span><span class="qf-stat-num">{pending_cnt}</span></div>
            <div class="qf-stat st-coral"><span class="qf-stat-lbl">Expired</span><span class="qf-stat-num">{expired_cnt}</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Subtle next-up strip when pending tasks exist
    pending_tasks = repo.list_tasks(status="pending", reference=ref)
    if pending_tasks:
        nxt = pending_tasks[0]
        st.markdown(
            f"""
            <div class="qf-next-strip">
                <span>Next: <strong>{html.escape(nxt.task)}</strong></span>
                <span class="qf-next-time">{nxt.human_countdown(ref)}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Compact clean 2-row Quick Add bar (never clips Date/Time or wraps button text)
    with st.form("quick_add_form", clear_on_submit=True):
        q_name = st.text_input("New task", placeholder="Add a new task...", label_visibility="collapsed")
        qa_d, qa_t, qa_btn = st.columns([1.5, 1.55, 1.05], gap="small")
        with qa_d:
            q_date = st.date_input("Date", value=ref.date(), label_visibility="collapsed")
        with qa_t:
            default_time = (ref + timedelta(hours=1)).replace(second=0, microsecond=0).time()
            q_time = st.time_input("Time", value=default_time, step=timedelta(minutes=5), label_visibility="collapsed")
        with qa_btn:
            q_submit = st.form_submit_button("+ Add", use_container_width=True)

        if q_submit:
            if not q_name.strip():
                st.toast("Enter a task name first.")
            else:
                dt = datetime.combine(q_date, q_time)
                if dt < now_local():
                    st.toast("Please pick a future time.")
                else:
                    repo.add_task(name=q_name, task_time=dt)
                    st.rerun()

    # Compact tab switch: Tasks | Analytics
    tab_tasks, tab_stats = st.tabs(["Tasks", "Analytics"])

    with tab_tasks:
        view_filter = st.pills(
            "Filter",
            options=["All", "Pending", "Done", "Expired"],
            default="All",
            label_visibility="collapsed",
        )
        search_q = st.text_input(
            "Search",
            placeholder="Search tasks...",
            label_visibility="collapsed",
        )

        status_map = {
            "All": "all",
            "Pending": "pending",
            "Done": "done",
            "Expired": "expired",
            None: "all",
        }
        items = repo.list_tasks(
            status=status_map.get(view_filter, "all"),
            search=search_q,
            reference=ref,
        )

        if not items:
            st.markdown('<div class="qf-empty">No tasks in this view.</div>', unsafe_allow_html=True)
        else:
            for item in items:
                _render_compact_task_row(repo, item, ref)

    with tab_stats:
        if total == 0:
            st.markdown('<div class="qf-empty">No analytics yet.</div>', unsafe_allow_html=True)
        else:
            st.progress(
                min(1.0, done_cnt / total),
                text=f"{metrics['completion_rate']}% completed ({done_cnt}/{total})",
            )
            c1, c2 = st.columns(2)
            df_all = pd.DataFrame([t.to_dict() for t in repo.list_tasks(reference=ref)])
            with c1:
                st.caption("By Status")
                df_status = pd.DataFrame(
                    {"Status": ["Done", "Pending", "Expired"], "Count": [done_cnt, pending_cnt, expired_cnt]}
                ).set_index("Status")
                st.bar_chart(df_status, color="#38bdf8", height=200)
            with c2:
                st.caption("By Category")
                st.bar_chart(df_all["category"].value_counts(), color="#34d399", height=200)
            st.download_button(
                "Export CSV",
                data=df_all.to_csv(index=False).encode("utf-8"),
                file_name=f"queflow_{ref.strftime('%Y%m%d')}.csv",
                mime="text/csv",
            )


def _render_compact_task_row(repo: TaskRepository, item: TaskItem, ref: datetime) -> None:
    s_key = item.status_key(ref)
    title_cls = "qf-t-title done" if item.is_done else "qf-t-title"
    prio_badge = (
        f'<span class="qf-tag tag-{item.priority}">{html.escape(item.priority)}</span>'
        if item.priority in ("urgent", "high", "low")
        else ""
    )
    cat_badge = (
        f'<span class="qf-tag tag-cat">{html.escape(item.category)}</span>'
        if item.category and item.category != "general"
        else ""
    )
    due_txt = item.human_countdown(ref)
    date_txt = item.scheduled_dt.strftime("%b %d, %I:%M %p").lstrip("0")

    row_l, row_r = st.columns([2.55, 1.75], gap="small")
    with row_l:
        st.markdown(
            f"""
            <div class="qf-task">
                <div class="qf-bar bar-{s_key}"></div>
                <div class="qf-t-main">
                    <div class="{title_cls}"><span>{html.escape(item.task)}</span>{prio_badge}{cat_badge}</div>
                    <div class="qf-t-sub">{date_txt} &middot; <span class="due-{s_key}">{due_txt}</span></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with row_r:
        b1, b2, b3 = st.columns([1, 1.35, 1], gap="small")
        with b1:
            if not item.is_done:
                if st.button("✓", key=f"dn_{item.id}", help="Mark done", use_container_width=True):
                    repo.mark_done(item.id, done=True)
                    st.rerun()
            else:
                if st.button("↺", key=f"un_{item.id}", help="Undo done", use_container_width=True):
                    repo.mark_done(item.id, done=False)
                    st.rerun()
        with b2:
            if not item.is_done:
                if st.button("+15", key=f"sn_{item.id}", help="Snooze 15 min", use_container_width=True):
                    repo.snooze_task(item.id, minutes=15)
                    st.rerun()
            else:
                st.write("")
        with b3:
            if st.button("×", key=f"dl_{item.id}", help="Delete", use_container_width=True):
                repo.delete_task(item.id)
                st.rerun()


def _render_kiuee_chat_pane(
    repo: TaskRepository,
    agent: KiueeAgent,
    desktop_speaker: VoiceSpeaker,
) -> None:
    # Chat header bar
    h_left, h_right = st.columns([2.35, 1.45], gap="small")
    with h_left:
        st.markdown(
            f"""
            <div class="qf-chat-head">
                <div class="qf-chat-id">
                    <span class="qf-avatar">{SVG_CHAT_AVATAR}</span>
                    <div>
                        <div class="qf-chat-name">Kiuee</div>
                        <div class="qf-chat-sub">Voice &amp; chat</div>
                    </div>
                </div>
                <span class="qf-dot"></span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with h_right:
        if st.button("Clear", key="clr_chat_btn", help="Clear conversation", use_container_width=True):
            repo.clear_assistant_logs()
            st.rerun()

    # Scrollable conversation history (borderless shadow-inset surface)
    logs = repo.list_assistant_logs(limit=30)
    latest_id = int(logs[-1]["id"]) if logs else 0
    latest_reply = str(logs[-1]["assistant_reply"]) if logs else ""

    with st.container(height=360, border=False, key="chat_scroll_box"):
        if not logs:
            st.markdown(
                '<div class="qf-chat-empty"><span>Press <strong>Space</strong> and talk, or type below.</span></div>',
                unsafe_allow_html=True,
            )
        else:
            bubbles = ['<div class="qf-msg-list">']
            for entry in logs:
                u_txt = html.escape(str(entry["user_text"]))
                a_txt = html.escape(str(entry["assistant_reply"]))
                bubbles.append(f'<div class="qf-bubble-row-user"><div class="qf-bubble-user">{u_txt}</div></div>')
                bubbles.append(f'<div class="qf-bubble-row-bot"><div class="qf-bubble-bot">{a_txt}</div></div>')
            bubbles.append("</div>")
            st.markdown("".join(bubbles), unsafe_allow_html=True)

    # Compact Spacebar push-to-talk + Wake word + Auto-TTS voice bridge
    components.html(
        build_kiuee_voice_bridge_html(
            latest_log_id=latest_id,
            latest_reply=latest_reply,
            tts_enabled=st.session_state.kiuee_tts,
            stt_lang=st.session_state.kiuee_stt_lang,
        ),
        height=52,
    )

    # Chat message composer (clean horizontal Send button)
    with st.form("kiuee_chat_form", clear_on_submit=True):
        c_in, c_btn = st.columns([2.7, 1.3], gap="small")
        with c_in:
            user_msg = st.text_input(
                "Message Kiuee",
                placeholder="Message Kiuee...",
                label_visibility="collapsed",
            )
        with c_btn:
            sent = st.form_submit_button("Send", use_container_width=True)

        if sent and user_msg.strip():
            decision = agent.handle_command(user_msg.strip(), source="chat")
            if decision and st.session_state.kiuee_desktop_tts:
                desktop_speaker.speak(decision.reply, block=False)
            st.rerun()

    st.markdown(
        '<div class="qf-chat-hint">Hold or tap <strong>Space</strong> outside inputs to speak &middot; Enter to send</div>',
        unsafe_allow_html=True,
    )


def _render_sidebar(
    repo: TaskRepository,
    agent: KiueeAgent,
    notifier: DesktopNotifier,
) -> None:
    with st.sidebar:
        st.markdown("#### Settings")

        st.session_state.kiuee_stt_lang = st.selectbox(
            "Voice Language",
            options=["en-US", "bn-BD"],
            format_func=lambda x: "English (US)" if x == "en-US" else "Bangla (BD)",
            index=0 if st.session_state.kiuee_stt_lang == "en-US" else 1,
        )

        provider_opts = ["auto", "ollama", "nlu", "gemini", "openai"]
        st.session_state.kiuee_provider = st.selectbox(
            "AI Engine",
            options=provider_opts,
            index=provider_opts.index(
                st.session_state.kiuee_provider if st.session_state.kiuee_provider in provider_opts else "auto"
            ),
        )
        st.caption(f"Active: {agent.llm.active_provider_label()}")

        st.divider()
        st.session_state.kiuee_tts = st.toggle("Voice Reply (Browser)", value=st.session_state.kiuee_tts)
        st.session_state.kiuee_desktop_tts = st.toggle("Mac System Voice (say)", value=st.session_state.kiuee_desktop_tts)
        st.session_state.kiuee_os_notif = st.toggle("Desktop Reminders", value=st.session_state.kiuee_os_notif)

        if st.button("Send Test Reminder", use_container_width=True):
            m = repo.get_metrics()
            notifier.notify(
                title="Queflow",
                message=f"{m['pending']} pending · {m['done']} done",
                kind="test",
                os_alert=True,
            )
            st.toast("Reminder sent")
