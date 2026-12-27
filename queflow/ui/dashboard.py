"""Clean, interactive, professional workspace UI for Queflow + Kiuee (emoji-free)."""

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
from queflow.models import TaskItem, now_local
from queflow.notifications.notifier import DesktopNotifier
from queflow.notifications.scheduler import ensure_background_daemon
from queflow.ui.styles import QUEFLOW_CSS
from queflow.voice.browser_widget import build_kiuee_voice_orb_html
from queflow.voice.tts import VoiceSpeaker


BRAND_SVG = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>'
)


@st.cache_resource
def _init_background_services(db_path: str):
    cfg = load_config(db_path=db_path)
    return ensure_background_daemon(cfg)


def render_queflow_app(db_path: Optional[str] = None) -> None:
    """Render the Queflow workspace."""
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

    # ── 1. MINIMAL TOP WORKSPACE BAR ──
    provider_short = html.escape(
        agent.llm.active_provider_label()
        .replace("Local Ollama", "Ollama")
        .replace("Built-in Smart NLU (Zero-Latency)", "Smart NLU")
        .replace("Built-in Smart NLU (Offline)", "Offline NLU")
    )
    st.markdown(
        f"""
        <div class="topbar">
            <div class="brand-group">
                <span class="brand-mark">{BRAND_SVG}</span>
                <span class="brand-name">Queflow</span>
                <span class="version-tag">v2.0</span>
            </div>
            <div class="status-group">
                <span class="engine-chip"><span class="dot-live"></span>Kiuee &middot; {provider_short}</span>
                <span class="clock-mono">{ref.strftime("%d %b %Y · %H:%M")}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── 2. SUBTLE PENDING REMINDER STRIP (only when active tasks exist) ──
    pending_tasks = repo.list_tasks(status="pending", reference=ref)
    if pending_tasks:
        next_due = pending_tasks[0]
        p_col1, p_col2, p_col3 = st.columns([4.2, 0.9, 0.9])
        with p_col1:
            st.markdown(
                f"""
                <div class="alert-strip">
                    <span><strong>{len(pending_tasks)} active</strong> &mdash; Next: {html.escape(next_due.task)}</span>
                    <span class="mono">{next_due.human_countdown(ref)}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with p_col2:
            if st.button("+15m", key="top_snz", help="Snooze next due task by 15m", use_container_width=True):
                repo.snooze_task(next_due.id, minutes=15)
                st.rerun()
        with p_col3:
            if st.button("✓ Done", key="top_done", help="Complete next due task", use_container_width=True):
                repo.mark_done(next_due.id)
                st.rerun()

    # ── 3. KIUEE VOICE & COMMAND BAR ──
    components.html(
        build_kiuee_voice_orb_html(
            last_spoken_reply=st.session_state.kiuee_last_reply,
            tts_enabled=st.session_state.kiuee_tts,
        ),
        height=66,
    )

    with st.form("kiuee_command_form", clear_on_submit=True):
        c_in, c_btn = st.columns([4.6, 0.9])
        with c_in:
            user_cmd = st.text_input(
                "Command Kiuee",
                placeholder='Command Kiuee — e.g. "add lab report tomorrow 5pm high" or "delete #2"',
                label_visibility="collapsed",
            )
        with c_btn:
            cmd_submitted = st.form_submit_button("Run ↵", use_container_width=True)

        if cmd_submitted and user_cmd.strip():
            decision = agent.handle_command(user_cmd.strip(), source="command_bar")
            if decision:
                st.session_state.kiuee_last_reply = decision.reply
                if st.session_state.kiuee_desktop_tts:
                    desktop_speaker.speak(decision.reply, block=False)
                st.rerun()

    # Interactive quick-command pills
    action_map = {
        "Active Queue": "Hey Kiuee, what tasks are pending?",
        "Briefing": "Hey Kiuee, give me my daily briefing",
        "Prune Completed": "Hey Kiuee, clear completed tasks",
        "Prune Overdue": "Hey Kiuee, clear expired tasks",
    }
    picked_pill = st.pills(
        "Quick Actions",
        options=list(action_map.keys()),
        selection_mode="single",
        default=None,
        label_visibility="collapsed",
        key="quick_pills",
    )
    if picked_pill:
        decision = agent.handle_command(action_map[picked_pill], source="pill")
        if decision:
            st.session_state.kiuee_last_reply = decision.reply
            if st.session_state.kiuee_desktop_tts:
                desktop_speaker.speak(decision.reply, block=False)
        del st.session_state["quick_pills"]
        st.rerun()

    if st.session_state.kiuee_last_reply:
        st.markdown(
            f"""
            <div class="reply-strip">
                <span class="reply-tag">Kiuee</span>
                <span>{html.escape(st.session_state.kiuee_last_reply)}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── 4. MINIMAL KPI METRIC STRIP ──
    total = int(metrics["total"])
    done_cnt = int(metrics["done"])
    pending_cnt = int(metrics["pending"])
    expired_cnt = int(metrics["expired"])

    st.markdown(
        f"""
        <div class="kpi-grid">
            <div class="kpi-tile">
                <div class="kpi-head"><span class="kpi-label">Total</span><span class="kpi-dot dot-total"></span></div>
                <div class="kpi-val">{total}</div>
            </div>
            <div class="kpi-tile">
                <div class="kpi-head"><span class="kpi-label">Pending</span><span class="kpi-dot dot-pending"></span></div>
                <div class="kpi-val">{pending_cnt}</div>
            </div>
            <div class="kpi-tile">
                <div class="kpi-head"><span class="kpi-label">Completed</span><span class="kpi-dot dot-done"></span></div>
                <div class="kpi-val">{done_cnt}</div>
            </div>
            <div class="kpi-tile">
                <div class="kpi-head"><span class="kpi-label">Overdue</span><span class="kpi-dot dot-expired"></span></div>
                <div class="kpi-val">{expired_cnt}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── 5. INTERACTIVE WORKSPACE TABS ──
    tab_tasks, tab_analytics, tab_activity = st.tabs(["Queue", "Analytics", "Activity"])

    with tab_tasks:
        _render_tasks_view(repo, ref)

    with tab_analytics:
        _render_analytics_view(repo, done_cnt, pending_cnt, expired_cnt, metrics, ref)

    with tab_activity:
        _render_activity_view(repo, notifier, metrics)


def _render_tasks_view(repo: TaskRepository, ref: datetime) -> None:
    t_bar1, t_bar2, t_bar3 = st.columns([2.5, 1.7, 1.0])
    with t_bar1:
        seg = st.segmented_control(
            "Status View",
            options=["All", "Pending", "Completed", "Overdue"],
            default="All",
            label_visibility="collapsed",
        )
    with t_bar2:
        search_q = st.text_input(
            "Filter",
            placeholder="Search tasks, #category...",
            label_visibility="collapsed",
        )
    with t_bar3:
        with st.popover("+ New Task", use_container_width=True):
            _render_new_task_popover(repo, ref)

    status_lookup = {
        "All": "all",
        "Pending": "pending",
        "Completed": "done",
        "Overdue": "expired",
        None: "all",
    }
    filtered = repo.list_tasks(
        status=status_lookup.get(seg, "all"),
        search=search_q,
        reference=ref,
    )

    if not filtered:
        st.markdown(
            '<div class="empty-box">No tasks match the current view.</div>',
            unsafe_allow_html=True,
        )
        return

    for item in filtered:
        _render_task_row(repo, item, ref)


def _render_new_task_popover(repo: TaskRepository, ref: datetime) -> None:
    with st.form("new_task_popover_form", clear_on_submit=True):
        name = st.text_input("Title", placeholder="Task title")
        d_col, t_col = st.columns(2)
        with d_col:
            date_val = st.date_input("Date", value=ref.date())
        with t_col:
            default_time = (ref + timedelta(hours=1)).replace(second=0, microsecond=0).time()
            time_val = st.time_input("Time", value=default_time, step=timedelta(minutes=5))

        p_col, c_col, r_col = st.columns(3)
        with p_col:
            prio_val = st.selectbox("Priority", options=list(PRIORITIES), index=1)
        with c_col:
            cat_val = st.selectbox("Category", options=list(CATEGORIES), index=0)
        with r_col:
            rem_val = st.number_input("Alert (m)", min_value=1, max_value=1440, value=15, step=5)

        notes_val = st.text_input("Notes", placeholder="Optional context")
        if st.form_submit_button("Create Task", use_container_width=True):
            if not name.strip():
                st.error("Title required.")
            else:
                task_dt = datetime.combine(date_val, time_val)
                if task_dt < now_local():
                    st.error("Time has already passed.")
                else:
                    repo.add_task(
                        name=name,
                        task_time=task_dt,
                        priority=prio_val,
                        category=cat_val,
                        notes=notes_val,
                        reminder_minutes=int(rem_val),
                    )
                    st.rerun()


def _render_task_row(repo: TaskRepository, item: TaskItem, ref: datetime) -> None:
    s_key = item.status_key(ref)
    ind_cls = f"ind-{s_key}"
    cnt_cls = f"countdown-{s_key}"
    title_cls = "task-title is-done" if item.is_done else "task-title"
    prio_cls = f"tag tag-{item.priority}"
    notes_part = f" &middot; {html.escape(item.notes)}" if item.notes else ""

    row_l, row_r = st.columns([3.8, 1.5])
    with row_l:
        st.markdown(
            f"""
            <div class="task-row">
                <div class="task-line-1">
                    <span class="state-indicator {ind_cls}"></span>
                    <span class="task-id-mono">#{item.id:02d}</span>
                    <span class="{title_cls}">{html.escape(item.task)}</span>
                    <span class="{prio_cls}">{html.escape(item.priority)}</span>
                    <span class="tag">{html.escape(item.category)}</span>
                </div>
                <div class="task-line-2">
                    <span>{item.scheduled_dt.strftime("%d %b · %H:%M")}</span>
                    <span>&middot;</span>
                    <span class="{cnt_cls}">{item.human_countdown(ref)}</span>{notes_part}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with row_r:
        a1, a2, a3 = st.columns(3)
        with a1:
            if not item.is_done:
                if st.button("✓", key=f"done_{item.id}", help="Mark completed", use_container_width=True):
                    repo.mark_done(item.id, done=True)
                    st.rerun()
            else:
                if st.button("↺", key=f"undo_{item.id}", help="Reopen task", use_container_width=True):
                    repo.mark_done(item.id, done=False)
                    st.rerun()
        with a2:
            with st.popover("⋯", use_container_width=True):
                st.caption(f"Task #{item.id:02d}")
                if not item.is_done:
                    s1, s2 = st.columns(2)
                    if s1.button("+15m", key=f"s15_{item.id}", use_container_width=True):
                        repo.snooze_task(item.id, minutes=15)
                        st.rerun()
                    if s2.button("+1h", key=f"s60_{item.id}", use_container_width=True):
                        repo.snooze_task(item.id, minutes=60)
                        st.rerun()
                new_p = st.selectbox(
                    "Priority",
                    options=list(PRIORITIES),
                    index=list(PRIORITIES).index(item.priority) if item.priority in PRIORITIES else 1,
                    key=f"ep_{item.id}",
                )
                new_c = st.selectbox(
                    "Category",
                    options=list(CATEGORIES),
                    index=list(CATEGORIES).index(item.category) if item.category in CATEGORIES else 0,
                    key=f"ec_{item.id}",
                )
                if st.button("Save Changes", key=f"sv_{item.id}", use_container_width=True):
                    repo.update_task(item.id, priority=new_p, category=new_c)
                    st.rerun()
        with a3:
            if st.button("×", key=f"del_{item.id}", help="Remove task", use_container_width=True):
                repo.delete_task(item.id)
                st.rerun()


def _render_analytics_view(
    repo: TaskRepository,
    done_cnt: int,
    pending_cnt: int,
    expired_cnt: int,
    metrics: dict,
    ref: datetime,
) -> None:
    all_tasks = repo.list_tasks(reference=ref)
    if not all_tasks:
        st.markdown('<div class="empty-box">No task metrics available.</div>', unsafe_allow_html=True)
        return

    st.progress(
        min(1.0, done_cnt / max(1, len(all_tasks))),
        text=f"Completion rate: {metrics['completion_rate']}% ({done_cnt} of {len(all_tasks)})",
    )

    c1, c2 = st.columns(2)
    df_all = pd.DataFrame([t.to_dict() for t in all_tasks])
    with c1:
        st.caption("DISTRIBUTION BY STATE")
        df_state = pd.DataFrame(
            {"State": ["Completed", "Pending", "Overdue"], "Tasks": [done_cnt, pending_cnt, expired_cnt]}
        ).set_index("State")
        st.bar_chart(df_state, height=210)
    with c2:
        st.caption("DISTRIBUTION BY PRIORITY")
        st.bar_chart(df_all["priority"].value_counts(), height=210)

    st.download_button(
        "Export CSV ↗",
        data=df_all.to_csv(index=False).encode("utf-8"),
        file_name=f"queflow_{ref.strftime('%Y%m%d_%H%M')}.csv",
        mime="text/csv",
    )


def _render_activity_view(
    repo: TaskRepository,
    notifier: DesktopNotifier,
    metrics: dict,
) -> None:
    col_a, col_b = st.columns([3.5, 1.5])
    with col_a:
        st.caption("RECENT COMMANDS & SYSTEM ALERTS")
    with col_b:
        if st.button("Dispatch Alert Check", use_container_width=True):
            notifier.notify(
                title="Queflow Status",
                message=f"{metrics['pending']} pending · {metrics['done']} completed · {metrics['expired']} overdue",
                kind="status_check",
                speak_text=f"You have {metrics['pending']} pending tasks.",
                os_alert=True,
            )
            st.rerun()

    logs = repo.list_assistant_logs(limit=8)
    notifs = repo.list_notifications(limit=8)

    l_col, n_col = st.columns(2)
    with l_col:
        st.caption("KIUEE LOG")
        if not logs:
            st.markdown('<div class="empty-box">No commands logged yet.</div>', unsafe_allow_html=True)
        else:
            for entry in reversed(logs):
                st.markdown(
                    f"""
                    <div class="task-row" style="margin-bottom:0.45rem;">
                        <div class="task-line-1">
                            <span class="tag">{html.escape(entry['intent'])}</span>
                            <span class="task-id-mono">{html.escape(entry['created_at'][-8:])}</span>
                        </div>
                        <div style="font-size:0.78rem; color:#e4e4e7; margin-top:4px;">{html.escape(entry['user_text'])}</div>
                        <div style="font-size:0.74rem; color:#9ca3af; margin-top:2px;">&rarr; {html.escape(entry['assistant_reply'])}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with n_col:
        st.caption("REMINDER DISPATCHES")
        if not notifs:
            st.markdown('<div class="empty-box">No alerts dispatched yet.</div>', unsafe_allow_html=True)
        else:
            for n in notifs:
                st.markdown(
                    f"""
                    <div class="task-row" style="margin-bottom:0.45rem;">
                        <div class="task-line-1">
                            <span class="tag">{html.escape(n.kind)}</span>
                            <span class="task-id-mono">{html.escape(n.created_at[-8:])}</span>
                        </div>
                        <div style="font-size:0.78rem; color:#e4e4e7; margin-top:4px;">{html.escape(n.title)}</div>
                        <div style="font-size:0.74rem; color:#9ca3af; margin-top:2px;">{html.escape(n.message)}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


def _render_sidebar(
    repo: TaskRepository,
    agent: KiueeAgent,
    notifier: DesktopNotifier,
    daemon,
) -> None:
    with st.sidebar:
        st.markdown("#### Preferences")

        provider_choice = st.selectbox(
            "Reasoning Engine",
            options=["auto", "ollama", "nlu", "gemini", "openai"],
            index=["auto", "ollama", "nlu", "gemini", "openai"].index(
                st.session_state.kiuee_provider
                if st.session_state.kiuee_provider in ("auto", "ollama", "nlu", "gemini", "openai")
                else "auto"
            ),
        )
        st.session_state.kiuee_provider = provider_choice
        st.caption(f"Engine: `{agent.llm.active_provider_label()}`")

        st.divider()
        st.session_state.kiuee_tts = st.toggle("Browser Speech", value=st.session_state.kiuee_tts)
        st.session_state.kiuee_desktop_tts = st.toggle("System Speech", value=st.session_state.kiuee_desktop_tts)
        st.session_state.kiuee_os_notif = st.toggle("Desktop Alerts", value=st.session_state.kiuee_os_notif)

        daemon_state = "Active" if daemon.is_running else "Stopped"
        st.caption(f"Reminder Service: `{daemon_state}`")

        if st.button("Run Reminder Scan", use_container_width=True):
            emitted = daemon.check_once(include_pending_digest=True, os_alert=True)
            if not emitted:
                metrics = repo.get_metrics()
                notifier.notify(
                    title="Queflow Check",
                    message=f"{metrics['pending']} pending · {metrics['expired']} overdue",
                    kind="manual_scan",
                    os_alert=True,
                )
            st.toast("Desktop alert dispatched")
