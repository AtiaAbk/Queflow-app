"""Queflow GUI alias (`streamlit run gui.py`) delegating to the unified Kiuee AI dashboard."""

from __future__ import annotations

from queflow.ui.dashboard import render_queflow_app

if __name__ == "__main__":
    render_queflow_app()
