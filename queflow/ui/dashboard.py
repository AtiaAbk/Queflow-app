"""
Queflow v2.0 Desktop & Mobile-Ready Dashboard.
Combines the colorful, intuitive, visible layout of the original Queflow with
shadow-separated elevation, custom vector symbols, and seamless 'Hey Kiuee' voice/text control.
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
from queflow.voice.browser_widget import build_kiuee_voice_orb_html
from queflow.voice.tts import VoiceSpeaker


# Clean rounded vector symbols (zero cartoon emojis)
SVG_LOGO = (
    '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>'
)
SVG_CLOCK = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>'
)
SVG_SPARK = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M12 3v18M3 12h18M5.6 5.6l12.8 12.8M18.4 5.6L5.6 18.4"/></svg>'
)
SVG_PLUS = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.4" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>'
)
SVG_LIST = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round"><path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/></svg>'
)
SVG_CHECK = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6L9 17l-5-5"/></svg>'
)
SVG_HOURGLASS = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 3"/></svg>'
)
SVG_ALERT = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/></svg>'
)
SVG_CHART = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round"><path d="M18 20V10M12 20V4M6 20v-6"/></svg>'
)


@st.cache_resource
def _init_background_services(db_path: str):
    cfg = load_config(db_path=db_path)
    return ensure_background_daemon(cfg)


def render_queflow_app(db_path: Optional[str] = None) -> None:
    """Render the complete, colorful, user-friendly Queflow Desktop & Mobile App UI."""
    st.set_page_config(
        page_title="Queflow",
        layout="centered",
        initial_sidebar_state="collapsed",
    )
    st.markdown(QUEFLOW_CSS, unsafe_allow_html=True)

    cfg = load_config(db_path=db_path)
    repo = TaskRepository(cfg.db_path)
    daemon = _init_background_services(cfg.db_path)

    if "kiuee_provider" not in st.session_state:
        st.session_state.kiuee_provider = cfg.llm_provider
    if "kiuee_tts" not in st.session_state:
        st.session_state.kiuee_tts = cfg.tts_enabled
    if "kiuee_desktop_tts" not in st.session_state:
        st.session_state.kiuee_desktop_tts = False
    if "kiuee_os_notif" not in st.session_state:
        st.session_state.kiuee_os_notif = cfg.notifications_enabled
    if "kiuee_last_reply" not in st.session_state:
        st.session_state.kiuee_last_reply = ""
    if "startup_checked" not in st.session_state:
        st.session_state.startup_checked = True
        new_alerts = daemon.check_once(include_pending_digest=True, os_alert=cfg.notifications_enabled)
        for alert in new_alerts[:2]:
            st.toast(f"{alert.title}: {alert.message}")

    cfg.llm_provider = st.session_state.kiuee_provider
    cfg.tts_enabled = st.session_state.kiuee_tts
    cfg.notifications_enabled = st.session_state.kiuee_os_notif
    daemon.config.notifications_enabled = cfg.notifications_enabled
    daemon.config.tts_enabled = cfg.tts_enabled

    agent = KiueeAgent(repo=repo, config=cfg)
    notifier = DesktopNotifier(repo=repo, config=cfg)
    desktop_speaker = VoiceSpeaker(enabled=st.session_state.kiuee_desktop_tts)

    _render_sidebar(repo, agent, notifier, daemon)

    ref = now_local()
    metrics = repo.get_metrics(ref)
    total = int(metrics["total"])
    done_cnt = int(metrics["done"])
    pending_cnt = int(metrics["pending"])
    expired_cnt = int(metrics["expired"])

    # ── 1. HERO HEADER (Upgraded Queflow signature header) ──
    st.markdown(
        f"""
        <div class="qf-hero">
            <div class="qf-brand-wrap">
                <div class="qf-logo-box">{SVG_LOGO}</div>
                <div>
                    <h1 class="qf-title"><span>Queflow</span></h1>
                    <div class="qf-sub">Smart Task Scheduler &amp; Voice Companion</div>
                </div>
            </div>
            <div class="qf-meta-pills">
                <div class="qf-clock-pill">{SVG_CLOCK}<span>{ref.strftime("%b %d, %Y  •  %I:%M %p")}</span></div>
                <div class="qf-engine-pill"><span class="qf-pulse-dot"></span><span>Kiuee Assistant Ready</span></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── 2. COLORFUL KPI OVERVIEW CARDS (Immediately visible at a glance!) ──
    st.markdown(
        f"""
        <div class="qf-kpi-grid">
            <div class="qf-kpi-card kpi-blue">
                <div class="qf-kpi-icon">{SVG_LIST}</div>
                <div class="qf-kpi-label">Total Tasks</div>
                <div class="qf-kpi-val">{total}</div>
            </div>
            <div class="qf-kpi-card kpi-mint">
                <div class="qf-kpi-icon">{SVG_CHECK}</div>
                <div class="qf-kpi-label">Completed</div>
                <div class="qf-kpi-val">{done_cnt}</div>
            </div>
            <div class="qf-kpi-card kpi-amber">
                <div class="qf-kpi-icon">{SVG_HOURGLASS}</div>
                <div class="qf-kpi-label">Pending</div>
                <div class="qf-kpi-val">{pending_cnt}</div>
            </div>
            <div class="qf-kpi-card kpi-coral">
                <div class="qf-kpi-icon">{SVG_ALERT}</div>
                <div class="qf-kpi-label">Expired</div>
                <div class="qf-kpi-val">{expired_cnt}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Active pending reminder banner (only shown when pending tasks exist)
    pending_tasks = repo.list_tasks(status="pending", reference=ref)
    if pending_tasks:
        next_due = pending_tasks[0]
        st.markdown(
            f"""
            <div class="qf-reminder-card">
                <span>Up Next: <strong>{html.escape(next_due.task)}</strong> &bull; {next_due.scheduled_dt.strftime("%b %d, %I:%M %p")}</span>
                <span class="qf-reminder-badge">{next_due.human_countdown(ref)}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── 3. VISIBLE VOICE & QUICK COMMAND ASSISTANT ("Hey Kiuee") ──
    st.markdown(
        f'<div class="qf-section-title"><span class="qf-sec-icon sec-violet">{SVG_SPARK}</span><span>Voice &amp; Smart Command</span></div>',
        unsafe_allow_html=True,
    )

    components.html(
        build_kiuee_voice_orb_html(
            last_spoken_reply=st.session_state.kiuee_last_reply,
            tts_enabled=st.session_state.kiuee_tts,
        ),
        height=102,
    )

    with st.form("kiuee_command_form", clear_on_submit=True):
        c_in, c_btn = st.columns([4.1, 1.2])
        with c_in:
            user_cmd = st.text_input(
                "Ask Kiuee",
                placeholder='Type or say: "Add math assignment tomorrow at 5pm" or "Finish homework"',
                label_visibility="collapsed",
            )
        with c_btn:
            cmd_submitted = st.form_submit_button("Ask Kiuee", use_container_width=True)

        if cmd_submitted and user_cmd.strip():
            decision = agent.handle_command(user_cmd.strip(), source="app")
            if decision:
                st.session_state.kiuee_last_reply = decision.reply
                if st.session_state.kiuee_desktop_tts:
                    desktop_speaker.speak(decision.reply, block=False)
                st.rerun()

    # Friendly 1-tap quick buttons
    qc1, qc2, qc3, qc4 = st.columns(4)
    triggered_quick: Optional[str] = None
    if qc1.button("Show Pending", use_container_width=True):
        triggered_quick = "Hey Kiuee, what tasks are pending?"
    if qc2.button("Daily Summary", use_container_width=True):
        triggered_quick = "Hey Kiuee, give me my daily briefing"
    if qc3.button("Clear Completed", use_container_width=True):
        triggered_quick = "Hey Kiuee, clear completed tasks"
    if qc4.button("Send Reminder", use_container_width=True):
        notifier.notify(
            title="Queflow Reminder",
            message=f"{pending_cnt} pending, {done_cnt} completed, {expired_cnt} expired.",
            kind="manual_reminder",
            speak_text=f"You currently have {pending_cnt} pending tasks in Queflow.",
            os_alert=True,
        )
        st.session_state.kiuee_last_reply = f"Desktop notification sent ({pending_cnt} pending tasks)."
        st.rerun()

    if triggered_quick:
        decision = agent.handle_command(triggered_quick, source="quick_button")
        if decision:
            st.session_state.kiuee_last_reply = decision.reply
            if st.session_state.kiuee_desktop_tts:
                desktop_speaker.speak(decision.reply, block=False)
            st.rerun()

    if st.session_state.kiuee_last_reply:
        st.markdown(
            f"""
            <div class="qf-reply-card">
                <span class="qf-reply-chip">Kiuee</span>
                <span>{html.escape(st.session_state.kiuee_last_reply)}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── 4. VISIBLE, CHILD-FRIENDLY "ADD NEW TASK" CARD ──
    st.markdown(
        f'<div class="qf-section-title"><span class="qf-sec-icon sec-blue">{SVG_PLUS}</span><span>Add New Task</span></div>',
        unsafe_allow_html=True,
    )
    with st.form("add_task_form", clear_on_submit=True):
        name = st.text_input("Task Name", placeholder="What do you want to get done?")
        r1_c1, r1_c2, r1_c3, r1_c4 = st.columns([1.35, 1.25, 1.1, 1.1])
        with r1_c1:
            date_val = st.date_input("Date", value=ref.date())
        with r1_c2:
            default_time = (ref + timedelta(hours=1)).replace(second=0, microsecond=0).time()
            time_val = st.time_input("Time", value=default_time, step=timedelta(minutes=5))
        with r1_c3:
            prio_val = st.selectbox(
                "Priority",
                options=[p.capitalize() for p in PRIORITIES],
                index=1,
            )
        with r1_c4:
            cat_val = st.selectbox(
                "Category",
                options=[c.capitalize() for c in CATEGORIES],
                index=0,
            )

        submitted = st.form_submit_button("+ Add Task", use_container_width=True)
        if submitted:
            if not name.strip():
                st.error("Please enter a task name.")
            else:
                task_dt = datetime.combine(date_val, time_val)
                if task_dt < now_local():
                    st.error("Please pick a future time.")
                else:
                    created = repo.add_task(
                        name=name,
                        task_time=task_dt,
                        priority=prio_val.lower(),
                        category=cat_val.lower(),
                    )
                    st.session_state.kiuee_last_reply = (
                        f"Added '{created.task}' for {created.scheduled_dt.strftime('%b %d at %I:%M %p')}."
                    )
                    st.rerun()

    # ── 5. INTERACTIVE TASK LIST (All controls visible & easy to tap) ──
    st.markdown(
        f'<div class="qf-section-title"><span class="qf-sec-icon sec-mint">{SVG_LIST}</span><span>Your Tasks</span></div>',
        unsafe_allow_html=True,
    )

    flt_col1, flt_col2 = st.columns([3.1, 1.9])
    with flt_col1:
        view_choice = st.pills(
            "Filter Tasks",
            options=["All", "Pending", "Completed", "Expired"],
            default="All",
            label_visibility="collapsed",
        )
    with flt_col2:
        search_q = st.text_input(
            "Search",
            placeholder="Search tasks...",
            label_visibility="collapsed",
        )

    status_map = {
        "All": "all",
        "Pending": "pending",
        "Completed": "done",
        "Expired": "expired",
        None: "all",
    }
    tasks_to_show = repo.list_tasks(
        status=status_map.get(view_choice, "all"),
        search=search_q,
        reference=ref,
    )

    if not tasks_to_show:
        st.markdown(
            '<div class="qf-empty-state">No tasks here yet — add one above or say <strong>"Hey Kiuee"</strong>!</div>',
            unsafe_allow_html=True,
        )
    else:
        for item in tasks_to_show:
            _render_task_item(repo, item, ref)

    # ── 6. VISIBLE ANALYTICS & PROGRESS SECTION (Just like upgraded original Queflow) ──
    st.markdown(
        f'<div class="qf-section-title"><span class="qf-sec-icon sec-amber">{SVG_CHART}</span><span>Progress &amp; Analytics</span></div>',
        unsafe_allow_html=True,
    )

    if total > 0:
        st.progress(
            min(1.0, done_cnt / total),
            text=f"Overall Progress: {metrics['completion_rate']}% ({done_cnt} of {total} tasks completed)",
        )
        ch1, ch2 = st.columns([3.2, 1.8])
        with ch1:
            df_status = pd.DataFrame(
                {
                    "Status": ["Completed", "Pending", "Expired"],
                    "Tasks": [done_cnt, pending_cnt, expired_cnt],
                }
            ).set_index("Status")
            st.bar_chart(df_status, color="#38bdf8", height=220)
        with ch2:
            all_rows = [t.to_dict() for t in repo.list_tasks(reference=ref)]
            df_export = pd.DataFrame(all_rows)
            st.caption("Category Breakdown")
            st.bar_chart(df_export["category"].value_counts(), color="#34d399", height=165)
            st.download_button(
                "Download CSV",
                data=df_export.to_csv(index=False).encode("utf-8"),
                file_name=f"queflow_tasks_{ref.strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True,
            )
    else:
        st.markdown(
            '<div class="qf-empty-state">Add tasks to see your live completion charts.</div>',
            unsafe_allow_html=True,
        )


def _render_task_item(repo: TaskRepository, item: TaskItem, ref: datetime) -> None:
    s_key = item.status_key(ref)
    status_word = "Completed" if s_key == "done" else "Expired" if s_key == "expired" else "Pending"
    title_cls = "qf-task-title done-text" if item.is_done else "qf-task-title"

    card_col, btn_col = st.columns([3.4, 1.9])
    with card_col:
        st.markdown(
            f"""
            <div class="qf-task-card">
                <div class="qf-accent-bar bar-{s_key}"></div>
                <div class="qf-task-body">
                    <div class="qf-task-top">
                        <span class="{title_cls}">{html.escape(item.task)}</span>
                        <span class="qf-status-pill st-{s_key}">{status_word}</span>
                        <span class="qf-chip chip-{item.priority}">{html.escape(item.priority)}</span>
                        <span class="qf-chip chip-cat">{html.escape(item.category)}</span>
                    </div>
                    <div class="qf-task-meta">
                        <span>{item.scheduled_dt.strftime("%b %d, %Y • %I:%M %p")}</span>
                        <span>&bull;</span>
                        <strong>{item.human_countdown(ref)}</strong>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with btn_col:
        b1, b2, b3 = st.columns(3)
        with b1:
            if not item.is_done:
                if st.button("✓ Done", key=f"dn_{item.id}", type="primary", use_container_width=True):
                    repo.mark_done(item.id, done=True)
                    st.rerun()
            else:
                if st.button("Undo", key=f"un_{item.id}", use_container_width=True):
                    repo.mark_done(item.id, done=False)
                    st.rerun()
        with b2:
            if not item.is_done:
                if st.button("+15m", key=f"sn_{item.id}", help="Add 15 minutes", use_container_width=True):
                    repo.snooze_task(item.id, minutes=15)
                    st.rerun()
        with b3:
            if st.button("Delete", key=f"dl_{item.id}", use_container_width=True):
                repo.delete_task(item.id)
                st.rerun()


def _render_sidebar(
    repo: TaskRepository,
    agent: KiueeAgent,
    notifier: DesktopNotifier,
    daemon,
) -> None:
    with st.sidebar:
        st.markdown("### Assistant Settings")

        provider_choice = st.selectbox(
            "AI Mode",
            options=["auto", "ollama", "nlu", "gemini", "openai"],
            index=["auto", "ollama", "nlu", "gemini", "openai"].index(
                st.session_state.kiuee_provider
                if st.session_state.kiuee_provider in ("auto", "ollama", "nlu", "gemini", "openai")
                else "auto"
            ),
        )
        st.session_state.kiuee_provider = provider_choice
        st.caption(f"Connected: {agent.llm.active_provider_label()}")

        st.session_state.kiuee_tts = st.toggle("Voice Replies", value=st.session_state.kiuee_tts)
        st.session_state.kiuee_desktop_tts = st.toggle("Mac System Voice", value=st.session_state.kiuee_desktop_tts)
        st.session_state.kiuee_os_notif = st.toggle("Desktop Reminders", value=st.session_state.kiuee_os_notif)

        if st.button("Test Desktop Reminder", use_container_width=True):
            metrics = repo.get_metrics()
            notifier.notify(
                title="Queflow Reminder",
                message=f"{metrics['pending']} pending tasks • {metrics['done']} completed",
                kind="test_alert",
                os_alert=True,
            )
            st.toast("Notification sent to your desktop")
