"""Queflow interactive CLI edition (`python code.py`) backed by SQLite & Kiuee AI commands."""

from __future__ import annotations

import os
import time
from datetime import datetime
from typing import Optional

from queflow.agent.orchestrator import KiueeAgent
from queflow.config import load_config
from queflow.db import TaskRepository
from queflow.models import DATETIME_FMT, now_local
from queflow.notifications.scheduler import ReminderDaemon


def get_current_time() -> datetime:
    return now_local()


def parse_datetime(date_str: str, time_str: str) -> Optional[datetime]:
    formats = (
        "%Y-%m-%d %H:%M",
        "%d/%m/%Y %H:%M",
        "%Y-%m-%d %I:%M %p",
        "%d/%m/%Y %I:%M %p",
    )
    combined = f"{date_str.strip()} {time_str.strip()}"
    for fmt in formats:
        try:
            return datetime.strptime(combined, fmt)
        except ValueError:
            continue
    return None


def show_header(repo: TaskRepository) -> None:
    os.system("cls" if os.name == "nt" else "clear")
    metrics = repo.get_metrics()
    print("\n==============================================================")
    print(" ⚡ QUEFLOW CLI + KIUEE AI  |", get_current_time().strftime("%B %d %Y, %I:%M %p"))
    print(
        f" 📊 Total: {metrics['total']} | ✅ Done: {metrics['done']} | "
        f"⏳ Pending: {metrics['pending']} | ❌ Expired: {metrics['expired']}"
    )
    print("==============================================================\n")


def add_task_interactive(repo: TaskRepository) -> None:
    show_header(repo)
    name = input("Enter task name: ").strip()
    date_s = input("Enter date (YYYY-MM-DD or DD/MM/YYYY): ").strip()
    time_s = input("Enter time (HH:MM or HH:MM AM/PM): ").strip()
    prio = input("Priority [low/medium/high/urgent] (default medium): ").strip() or "medium"

    dt = parse_datetime(date_s, time_s)
    if not dt:
        print("❌ Invalid date/time format!")
        input("Press Enter...")
        return
    if dt < get_current_time():
        print("❌ Date/Time has already passed!")
        input("Press Enter...")
        return

    created = repo.add_task(name=name, task_time=dt.strftime(DATETIME_FMT), priority=prio)
    print(f"✅ Task #{created.id} '{created.task}' added successfully!")
    input("Press Enter...")


def view_tasks_interactive(repo: TaskRepository, pause: bool = True) -> None:
    show_header(repo)
    items = repo.list_tasks()
    if not items:
        print("No tasks available.\n")
        if pause:
            input("Press Enter...")
        return

    print("SCHEDULED TASKS:\n")
    ref = get_current_time()
    for item in items:
        print(
            f"  #{item.id:<3} | {item.task:<26} | {item.time} | "
            f"{item.priority.upper():<6} | {item.status_label(ref)} ({item.human_countdown(ref)})"
        )
    if pause:
        input("\nPress Enter...")


def mark_done_interactive(repo: TaskRepository) -> None:
    view_tasks_interactive(repo, pause=False)
    try:
        tid = int(input("\nEnter task ID (#) to mark done: ").strip().lstrip("#"))
        updated = repo.mark_done(tid)
        print(f"✅ Marked '{updated.task}' as Done!" if updated else "❌ Task ID not found!")
    except ValueError:
        print("❌ Invalid task ID!")
    input("Press Enter...")


def delete_task_interactive(repo: TaskRepository) -> None:
    view_tasks_interactive(repo, pause=False)
    try:
        tid = int(input("\nEnter task ID (#) to delete: ").strip().lstrip("#"))
        removed = repo.delete_task(tid)
        print(f"🗑 Deleted '{removed.task}'!" if removed else "❌ Task ID not found!")
    except ValueError:
        print("❌ Invalid task ID!")
    input("Press Enter...")


def ask_kiuee_interactive(agent: KiueeAgent) -> None:
    print('\n🤖 Ask Kiuee (e.g. "Hey Kiuee add quiz tomorrow 10am", "delete #2", "pending tasks"):')
    cmd = input("You > ").strip()
    if cmd:
        decision = agent.handle_command(cmd, source="cli")
        if decision:
            print(f"\n🤖 Kiuee [{decision.intent}]: {decision.reply}")
    input("\nPress Enter...")


def run_cli() -> None:
    cfg = load_config()
    repo = TaskRepository(cfg.db_path)
    agent = KiueeAgent(repo=repo, config=cfg)
    daemon = ReminderDaemon(repo=repo, config=cfg)
    daemon.start()

    try:
        while True:
            show_header(repo)
            print("1. Add Task")
            print("2. View Tasks")
            print("3. Mark Task Done")
            print("4. Delete Task")
            print('5. Ask Kiuee AI ("Hey Kiuee ...")')
            print("6. Trigger Pending Reminder Check")
            print("7. Exit")

            choice = input("\nChoose option: ").strip()
            if choice == "1":
                add_task_interactive(repo)
            elif choice == "2":
                view_tasks_interactive(repo)
            elif choice == "3":
                mark_done_interactive(repo)
            elif choice == "4":
                delete_task_interactive(repo)
            elif choice == "5":
                ask_kiuee_interactive(agent)
            elif choice == "6":
                alerts = daemon.check_once(include_pending_digest=True, os_alert=True)
                print(f"\n🔔 Dispatched {len(alerts)} reminder notification(s).")
                time.sleep(1.5)
            elif choice == "7":
                print("Closing Queflow CLI...")
                break
            else:
                print("Invalid choice!")
                time.sleep(0.8)
    except KeyboardInterrupt:
        print("\nProgram closed safely.")
    finally:
        daemon.stop()


if __name__ == "__main__":
    run_cli()
