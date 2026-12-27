"""Queflow Streamlit UI launcher (`streamlit run quaeflow.py`) powered by Kiuee AI."""

from __future__ import annotations

from app import add_task, delete_task, get_task_status, get_tasks, mark_done, now
from queflow.ui.dashboard import render_queflow_app

__all__ = [
    "now",
    "get_task_status",
    "add_task",
    "get_tasks",
    "mark_done",
    "delete_task",
    "render_queflow_app",
]

if __name__ == "__main__":
    render_queflow_app()
