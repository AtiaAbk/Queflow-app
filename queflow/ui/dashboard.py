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
