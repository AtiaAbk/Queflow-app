"""Main Streamlit dashboard integrating Queflow Task Manager with the Kiuee Voice & Text AI Agent."""

from __future__ import annotations

import html
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from queflow.agent.orchestrator import KiueeAgent
from queflow.config import CATEGORIES, PRIORITIES, KiueeConfig, load_config
from queflow.db import TaskRepository
from queflow.models import now_local
from queflow.notifications.notifier import DesktopNotifier
from queflow.notifications.scheduler import ensure_background_daemon
from queflow.ui.styles import QUEFLOW_CSS
from queflow.voice.browser_widget import build_kiuee_voice_orb_html
from queflow.voice.tts import VoiceSpeaker


@st.cache_resource
def _init_background_services(db_path: str):
    """Initialize and keep the background ReminderDaemon alive across Streamlit reruns."""
    cfg = load_config(db_path=db_path)
    daemon = ensure_background_daemon(cfg)
    return daemon


def render_queflow_app(db_path: Optional[str] = None) -> None:
    """Render the full Queflow AI + Kiuee Assistant dashboard."""
    st.set_page_config(
        page_title="Queflow AI • Kiuee Assistant",
        page_icon="⚡",
        layout="centered",
    )
    st.markdown(QUEFLOW_CSS, unsafe_allow_html=True)

    cfg = load_config(db_path=db_path)
    repo = TaskRepository(cfg.db_path)
    daemon = _init_background_services(cfg.db_path)

    # Session state defaults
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
            st.toast(f"{alert.title} — {alert.message}", icon="🔔")

    # Apply interactive sidebar overrides
    cfg.llm_provider = st.session_state.kiuee_provider
    cfg.tts_enabled = st.session_state.kiuee_tts
    cfg.notifications_enabled = st.session_state.kiuee_os_notif
    daemon.config.notifications_enabled = cfg.notifications_enabled
    daemon.config.tts_enabled = cfg.tts_enabled

    agent = KiueeAgent(repo=repo, config=cfg)
    notifier = DesktopNotifier(repo=repo, config=cfg)
    desktop_speaker = VoiceSpeaker(enabled=st.session_state.kiuee_desktop_tts)

    _render_sidebar(cfg, repo, agent, notifier, daemon)

    ref = now_local()
    metrics = repo.get_metrics(ref)

    # ── HERO HEADER ──
    provider_badge = html.escape(agent.llm.active_provider_label())
    st.markdown(
        f"""
        <div class="app-header">
            <div class="header-top">
                <div class="app-title">⚡ <span>Queflow</span> AI</div>
                <div class="ai-pill">🟢 Kiuee Active • {provider_badge}</div>
            </div>
            <div class="app-tagline">
                Deadline-aware task manager with voice wake-word (<strong>"Hey Kiuee"</strong>), smart NLU/LLM commands &amp; desktop reminders.
            </div>
            <div class="meta-bar">
                <div class="current-time">🕒 {ref.strftime("%B %d, %Y  —  %I:%M %p")}</div>
                <div class="wake-hint">🎙️ Say "Hey Kiuee, add assignment tomorrow at 5pm"</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── LIVE PENDING TASK & REMINDER ALERT BANNER ──
    pending_tasks = repo.list_tasks(status="pending")
    if pending_tasks:
        next_due = pending_tasks[0]
        due_soon_count = int(metrics["due_soon"])
        urgency_note = (
            f" • <strong>{due_soon_count} due within 30 mins!</strong>"
            if due_soon_count > 0
            else ""
        )
        st.markdown(
            f"""
            <div class="reminder-banner">
                🔔 <strong>Kiuee Reminder:</strong> You have <strong>{len(pending_tasks)} pending task{'s' if len(pending_tasks) != 1 else ''}</strong>{urgency_note}<br/>
                ⏭️ Next deadline: <strong>{html.escape(next_due.task)}</strong> ({next_due.human_countdown(ref)} — {next_due.scheduled_dt.strftime('%b %d, %I:%M %p')})
            </div>
            """,
            unsafe_allow_html=True,
        )
        b_col1, b_col2, b_col3 = st.columns([1.4, 1.3, 1.3])
        with b_col1:
            if st.button("🔔 Push Desktop Reminder", use_container_width=True):
                notifier.notify(
                    title=f"⏳ {len(pending_tasks)} Pending Task(s) in Queflow",
                    message=f"Next up: '{next_due.task}' ({next_due.human_countdown(ref)})",
                    kind="manual_reminder",
                    task_id=next_due.id,
                    speak_text=f"Hey! Kiuee reminder: you have {len(pending_tasks)} pending tasks. Next up is {next_due.task}, {next_due.human_countdown(ref)}.",
                    os_alert=True,
                )
                st.toast("Desktop & voice reminder dispatched!", icon="🔔")
        with b_col2:
            if st.button(f"⏰ Snooze #{next_due.id} (+15m)", use_container_width=True):
                repo.snooze_task(next_due.id, minutes=15)
                st.toast(f"Snoozed '{next_due.task}' by 15 minutes.", icon="⏰")
                st.rerun()
        with b_col3:
            if st.button(f"✔️ Complete #{next_due.id}", use_container_width=True):
                repo.mark_done(next_due.id)
                st.toast(f"Completed '{next_due.task}'!", icon="✅")
                st.rerun()

    # ── KIUEE AI VOICE & TEXT ASSISTANT HUB ──
    st.markdown('<div class="section-header">🤖 Kiuee AI Voice &amp; Command Assistant</div>', unsafe_allow_html=True)

    components.html(
        build_kiuee_voice_orb_html(
            last_spoken_reply=st.session_state.kiuee_last_reply,
            tts_enabled=st.session_state.kiuee_tts,
        ),
        height=118,
    )

    with st.form("kiuee_command_form", clear_on_submit=True):
        c_in, c_btn = st.columns([3.6, 1.4])
        with c_in:
            user_cmd = st.text_input(
                "Ask Kiuee (Voice or Text)",
                placeholder='e.g. "Hey Kiuee, add lab report tomorrow at 5pm high priority" or "delete homework"',
                label_visibility="collapsed",
            )
        with c_btn:
            cmd_submitted = st.form_submit_button("⚡ Send to Kiuee", use_container_width=True)

        if cmd_submitted and user_cmd.strip():
            decision = agent.handle_command(user_cmd.strip(), source="streamlit")
            if decision:
                st.session_state.kiuee_last_reply = decision.reply
                if st.session_state.kiuee_desktop_tts:
                    desktop_speaker.speak(decision.reply, block=False)
                st.toast(f"Kiuee ({decision.intent}): {decision.reply}", icon="🤖")
                st.rerun()

    # Quick-action chips
    q1, q2, q3, q4 = st.columns(4)
    quick_cmd: Optional[str] = None
    if q1.button("📋 What's Pending?", use_container_width=True):
        quick_cmd = "Hey Kiuee, what tasks are pending?"
    if q2.button("📊 Daily Briefing", use_container_width=True):
        quick_cmd = "Hey Kiuee, give me my daily briefing"
    if q3.button("🧹 Clear Done", use_container_width=True):
        quick_cmd = "Hey Kiuee, clear completed tasks"
    if q4.button("🗑 Clear Expired", use_container_width=True):
        quick_cmd = "Hey Kiuee, clear expired tasks"

    if quick_cmd:
        decision = agent.handle_command(quick_cmd, source="quick_chip")
        if decision:
            st.session_state.kiuee_last_reply = decision.reply
            if st.session_state.kiuee_desktop_tts:
                desktop_speaker.speak(decision.reply, block=False)
            st.rerun()

    # Show latest Kiuee conversation turns
    logs = repo.list_assistant_logs(limit=4)
    if logs:
        latest = logs[-1]
        st.markdown(
            f"""
            <div class="kiuee-box">
                <div class="chat-user">🗣️ You ({html.escape(latest['source'])}): “{html.escape(latest['user_text'])}”</div>
                <div class="chat-kiuee">🤖 <strong>Kiuee:</strong> {html.escape(latest['assistant_reply'])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.expander("💬 Recent Kiuee Conversation History", expanded=False):
            for entry in reversed(logs):
                st.caption(f"{entry['created_at']} • via `{entry['provider']}` (`{entry['intent']}`)")
                st.markdown(f"**You:** {entry['user_text']}  \n**🤖 Kiuee:** {entry['assistant_reply']}")
                st.divider()

    st.divider()

    # ── MANUAL ADD NEW TASK FORM ──
    st.markdown('<div class="section-header">➕ Schedule New Task</div>', unsafe_allow_html=True)
    with st.form("task_form", clear_on_submit=True):
        name = st.text_input("Task Name", placeholder="e.g., Submit Software Engineering Report")
        col_d, col_t = st.columns(2)
        with col_d:
            date_val = st.date_input("Target Date", value=ref.date())
        with col_t:
            default_time = (ref + timedelta(hours=1)).replace(second=0, microsecond=0).time()
            time_val = st.time_input("Target Time", value=default_time, step=timedelta(minutes=5))

        col_p, col_c, col_r = st.columns(3)
        with col_p:
            prio_val = st.selectbox("Priority", options=list(PRIORITIES), index=1)
        with col_c:
            cat_val = st.selectbox("Category", options=list(CATEGORIES), index=0)
        with col_r:
            rem_val = st.number_input("Remind Before (min)", min_value=1, max_value=1440, value=15, step=5)

        notes_val = st.text_input("Optional Notes", placeholder="Links, room number, checklist...")
        submitted = st.form_submit_button("➕ Add Task", use_container_width=True)

        if submitted:
            if not name.strip():
                st.error("Task name is required.")
            else:
                task_dt = datetime.combine(date_val, time_val)
                if task_dt < now_local():
                    st.error("Selected date & time has already passed.")
                else:
                    created = repo.add_task(
                        name=name,
                        task_time=task_dt,
                        priority=prio_val,
                        category=cat_val,
                        notes=notes_val,
                        reminder_minutes=int(rem_val),
                    )
                    st.success(
                        f"Added '{created.task}' for {created.scheduled_dt.strftime('%b %d, %Y %I:%M %p')} "
                        f"(Kiuee reminder set {created.reminder_minutes}m before)."
                    )
                    st.rerun()

    st.divider()

    # ── FILTERABLE TASK LIST ──
    st.markdown('<div class="section-header">📌 Scheduled Tasks</div>', unsafe_allow_html=True)
    f1, f2, f3, f4 = st.columns([1.2, 1.1, 1.1, 1.6])
    with f1:
        status_filter = st.selectbox("Status", ["All", "Pending", "Done", "Expired"])
    with f2:
        prio_filter = st.selectbox("Priority Filter", ["All"] + [p.capitalize() for p in PRIORITIES])
    with f3:
        cat_filter = st.selectbox("Category Filter", ["All"] + [c.capitalize() for c in CATEGORIES])
    with f4:
        search_q = st.text_input("Search", placeholder="Filter by keyword...")

    filtered_tasks = repo.list_tasks(
        status=status_filter.lower(),
        priority=prio_filter.lower(),
        category=cat_filter.lower(),
        search=search_q,
    )

    if not filtered_tasks:
        st.info("No matching tasks found. Say 'Hey Kiuee, add a task...' or use the form above!")
    else:
        for item in filtered_tasks:
            status_str = item.status_label(ref)
            status_key = item.status_key(ref)
            status_class = (
                "status-done"
                if status_key == "done"
                else "status-expired"
                if status_key == "expired"
                else "status-pending"
            )
            prio_class = f"prio-{item.priority}"
            notes_html = (
                f'<p class="task-notes">📝 {html.escape(item.notes)}</p>'
                if item.notes
                else ""
            )

            col_left, col_right = st.columns([3.1, 1.9])
            with col_left:
                st.markdown(
                    f"""
                    <div class="task-card">
                        <div class="task-top">
                            <p class="task-name">#{item.id} {html.escape(item.task)}</p>
                            <span class="badge-prio {prio_class}">{html.escape(item.priority)}</span>
                            <span class="badge-cat">#{html.escape(item.category)}</span>
                        </div>
                        <p class="task-time">🕐 {item.time} • <strong>{item.human_countdown(ref)}</strong> • 🔔 {item.reminder_minutes}m alert</p>
                        {notes_html}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with col_right:
                st.markdown(
                    f'<p class="{status_class}" style="margin:0.45rem 0 0.35rem 0; font-size:0.88rem;">{status_str}</p>',
                    unsafe_allow_html=True,
                )
                act1, act2, act3 = st.columns(3)
                with act1:
                    if not item.is_done:
                        if st.button("✔️", key=f"done_{item.id}", help="Mark Done", use_container_width=True):
                            repo.mark_done(item.id)
                            st.rerun()
                with act2:
                    if not item.is_done:
                        if st.button("⏰", key=f"snz_{item.id}", help="Snooze +15m", use_container_width=True):
                            repo.snooze_task(item.id, minutes=15)
                            st.rerun()
                with act3:
                    if st.button("🗑", key=f"del_{item.id}", help="Delete Task", use_container_width=True):
                        repo.delete_task(item.id)
                        st.rerun()

    st.divider()

    # ── OVERVIEW KPI CARDS ──
    total = int(metrics["total"])
    done_cnt = int(metrics["done"])
    pending_cnt = int(metrics["pending"])
    expired_cnt = int(metrics["expired"])

    st.markdown('<div class="section-header">📊 Overview &amp; Productivity Pulse</div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="metric-grid">
            <div class="metric-card mc-total">
                <span class="metric-icon">📋</span>
                <p class="metric-label">Total</p>
                <p class="metric-value">{total}</p>
            </div>
            <div class="metric-card mc-done">
                <span class="metric-icon">✅</span>
                <p class="metric-label">Done</p>
                <p class="metric-value">{done_cnt}</p>
            </div>
            <div class="metric-card mc-pending">
                <span class="metric-icon">⏳</span>
                <p class="metric-label">Pending</p>
                <p class="metric-value">{pending_cnt}</p>
            </div>
            <div class="metric-card mc-expired">
                <span class="metric-icon">❌</span>
                <p class="metric-label">Expired</p>
                <p class="metric-value">{expired_cnt}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if total > 0:
        st.progress(
            min(1.0, done_cnt / total),
            text=f"Completion Rate: {metrics['completion_rate']}% ({done_cnt}/{total} tasks completed)",
        )

    st.divider()

    # ── ANALYTICS & EXPORT ──
    st.markdown('<div class="section-header">📈 Analytics &amp; Export</div>', unsafe_allow_html=True)
    all_tasks = repo.list_tasks()
    if all_tasks:
        tab_status, tab_cat, tab_export = st.tabs(["Status Breakdown", "By Category & Priority", "Export CSV"])
        with tab_status:
            df_status = pd.DataFrame(
                {
                    "Status": ["Done", "Pending", "Expired"],
                    "Count": [done_cnt, pending_cnt, expired_cnt],
                }
            )
            st.bar_chart(df_status.set_index("Status"))
        with tab_cat:
            df_all = pd.DataFrame([t.to_dict() for t in all_tasks])
            c_chart1, c_chart2 = st.columns(2)
            with c_chart1:
                st.caption("Tasks by Category")
                st.bar_chart(df_all["category"].value_counts())
            with c_chart2:
                st.caption("Tasks by Priority")
                st.bar_chart(df_all["priority"].value_counts())
        with tab_export:
            df_export = pd.DataFrame([t.to_dict() for t in all_tasks])
            st.dataframe(
                df_export[["id", "task", "time", "status", "priority", "category", "countdown"]],
                use_container_width=True,
            )
            st.download_button(
                "⬇️ Download Tasks CSV",
                data=df_export.to_csv(index=False).encode("utf-8"),
                file_name=f"queflow_tasks_{ref.strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv",
            )
    else:
        st.info("No analytics data to display yet.")


def _render_sidebar(
    cfg: KiueeConfig,
    repo: TaskRepository,
    agent: KiueeAgent,
    notifier: DesktopNotifier,
    daemon,
) -> None:
    with st.sidebar:
        st.markdown("## ⚡ Kiuee Control Center")
        st.caption('Wake phrase: **"Hey Kiuee"**')

        provider_choice = st.selectbox(
            "AI Reasoning Provider",
            options=["auto", "ollama", "nlu", "gemini", "openai"],
            index=["auto", "ollama", "nlu", "gemini", "openai"].index(
                st.session_state.kiuee_provider
                if st.session_state.kiuee_provider in ("auto", "ollama", "nlu", "gemini", "openai")
                else "auto"
            ),
            help="Auto uses local Ollama (if running) + zero-latency English/Banglish Smart NLU.",
        )
        st.session_state.kiuee_provider = provider_choice
        st.info(f"Active Brain: **{agent.llm.active_provider_label()}**")

        st.session_state.kiuee_tts = st.toggle(
            "🔊 Browser Voice Replies",
            value=st.session_state.kiuee_tts,
        )
        st.session_state.kiuee_desktop_tts = st.toggle(
            "🗣️ Native OS Voice (macOS say / pyttsx3)",
            value=st.session_state.kiuee_desktop_tts,
        )
        st.session_state.kiuee_os_notif = st.toggle(
            "🔔 Desktop OS Notifications",
            value=st.session_state.kiuee_os_notif,
        )

        daemon_label = "🟢 Running" if daemon.is_running else "🔴 Stopped"
        st.caption(f"Background Reminder Daemon: **{daemon_label}**")

        if st.button("🔔 Scan & Notify Pending Now", use_container_width=True):
            emitted = daemon.check_once(include_pending_digest=True, os_alert=True)
            if emitted:
                st.success(f"Sent {len(emitted)} reminder notification(s)!")
            else:
                metrics = repo.get_metrics()
                notifier.notify(
                    title="⚡ Kiuee Notification Check",
                    message=f"{metrics['pending']} pending, {metrics['done']} done, {metrics['expired']} expired.",
                    kind="health_check",
                    speak_text=f"Kiuee is active! You have {metrics['pending']} pending tasks.",
                    os_alert=True,
                )
                st.success("Test desktop notification dispatched!")

        st.divider()
        st.markdown("### 🔔 Notification Feed")
        notifs = repo.list_notifications(limit=10)
        if not notifs:
            st.caption("No notifications emitted yet.")
        else:
            if st.button("Mark All Read", use_container_width=True):
                repo.mark_notifications_read()
                st.rerun()
            for n in notifs:
                unread_dot = "🟦 " if not n.is_read else ""
                st.markdown(f"**{unread_dot}{n.title}**")
                st.caption(f"{n.created_at} — {n.message}")

        st.divider()
        st.markdown("### 🖥️ Desktop Voice Mode")
        st.code("python kiuee.py\npython kiuee.py --hud", language="bash")
        st.caption("Run `kiuee.py` in terminal for background OS mic wake-word & floating HUD.")
