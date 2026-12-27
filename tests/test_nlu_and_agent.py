"""Integration tests for KiueeAgent NLU + SQLite task add, complete, snooze, and delete commands."""

from datetime import datetime
from pathlib import Path

from queflow.agent.orchestrator import KiueeAgent
from queflow.config import KiueeConfig
from queflow.db import TaskRepository


REF = datetime(2026, 12, 28, 12, 0, 0)


def _make_agent(tmp_path: Path) -> tuple[KiueeAgent, TaskRepository]:
    db_file = str(tmp_path / "test_tasks.db")
    cfg = KiueeConfig(db_path=db_file, llm_provider="nlu", tts_enabled=False, notifications_enabled=False)
    repo = TaskRepository(db_file)
    return KiueeAgent(repo=repo, config=cfg), repo


def test_voice_wake_add_complete_and_delete_flow(tmp_path: Path):
    agent, repo = _make_agent(tmp_path)

    # 1. Add via "Hey Kiuee"
    res_add = agent.handle_command(
        "Hey Kiuee, add submit lab report tomorrow at 5pm high priority",
        source="voice",
        reference=REF,
    )
    assert res_add is not None
    assert res_add.intent == "add_task"
    tasks = repo.list_tasks()
    assert len(tasks) == 1
    assert "lab report" in tasks[0].task.lower()
    assert tasks[0].priority == "high"
    assert tasks[0].category == "study"

    # 2. Query pending tasks
    res_list = agent.handle_command("Hey Kiuee, what tasks are pending?", reference=REF)
    assert res_list is not None
    assert res_list.intent == "list_tasks"
    assert "1 pending task" in res_list.reply.lower()

    # 3. Mark done by fuzzy name
    res_done = agent.handle_command("Hey Kiuee, mark lab report as done", reference=REF)
    assert res_done is not None
    assert res_done.intent == "complete_task"
    assert repo.list_tasks()[0].is_done is True

    # 4. Delete by fuzzy name
    res_del = agent.handle_command("Hey Kiuee, delete lab report", reference=REF)
    assert res_del is not None
    assert res_del.intent == "delete_task"
    assert len(repo.list_tasks()) == 0


def test_banglish_add_done_and_remove_commands(tmp_path: Path):
    agent, repo = _make_agent(tmp_path)

    r1 = agent.handle_command("Hey Kiuee assignment ajke rat 9 tay add koro", reference=REF)
    assert r1 is not None and r1.intent == "add_task"
    assert len(repo.list_tasks()) == 1

    r2 = agent.handle_command("assignment done koro", reference=REF)
    assert r2 is not None and r2.intent == "complete_task"
    assert repo.list_tasks()[0].is_done is True

    r3 = agent.handle_command("assignment delete koro", reference=REF)
    assert r3 is not None and r3.intent == "delete_task"
    assert len(repo.list_tasks()) == 0


def test_snooze_and_bulk_delete_expired(tmp_path: Path):
    agent, repo = _make_agent(tmp_path)
    t1 = repo.add_task("Old Expired Quiz", datetime(2026, 12, 28, 9, 0, 0))
    t2 = repo.add_task("Project Presentation", datetime(2026, 12, 28, 13, 0, 0))
    assert t1.is_expired(REF)
    assert t2.is_pending(REF)

    snz = agent.handle_command("Hey Kiuee snooze project presentation by 30 minutes", reference=REF)
    assert snz is not None and snz.intent == "snooze_task"
    refreshed = repo.get_task_by_id(t2.id)
    assert refreshed is not None
    assert refreshed.scheduled_dt == datetime(2026, 12, 28, 13, 30, 0)

    clr = agent.handle_command("Hey Kiuee clear all expired tasks", reference=REF)
    assert clr is not None and clr.intent == "bulk_delete"
    remaining = repo.list_tasks()
    assert len(remaining) == 1
    assert remaining[0].id == t2.id
