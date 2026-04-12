import json
import os
from datetime import datetime

TASKS_PATH = "pluto_tasks.json"

def load_tasks() -> list[dict]:
    if not os.path.exists(TASKS_PATH):
        return []
    with open(TASKS_PATH, "r") as f:
        return json.load(f)

def save_tasks(tasks: list[dict]):
    with open(TASKS_PATH, "w") as f:
        json.dump(tasks, f, indent=2)

def add_task(title: str, deadline: str = None) -> str:
    tasks = load_tasks()
    task = {
        "id": len(tasks) + 1,
        "title": title,
        "deadline": deadline,
        "done": False,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    tasks.append(task)
    save_tasks(tasks)
    msg = f"Task added: {title}"
    if deadline:
        msg += f" (due: {deadline})"
    return msg

def list_tasks(show_done: bool = False) -> str:
    tasks = load_tasks()
    if not tasks:
        return "No tasks yet."
    filtered = tasks if show_done else [t for t in tasks if not t["done"]]
    if not filtered:
        return "No pending tasks."
    lines = []
    for t in filtered:
        status = "✓" if t["done"] else "○"
        deadline = f" — due: {t['deadline']}" if t.get("deadline") else ""
        lines.append(f"{status} [{t['id']}] {t['title']}{deadline}")
    return "\n".join(lines)

def complete_task(task_id: int) -> str:
    tasks = load_tasks()
    for t in tasks:
        if t["id"] == task_id:
            t["done"] = True
            save_tasks(tasks)
            return f"Task completed: {t['title']}"
    return f"Task {task_id} not found."

def delete_task(task_id: int) -> str:
    tasks = load_tasks()
    filtered = [t for t in tasks if t["id"] != task_id]
    if len(filtered) == len(tasks):
        return f"Task {task_id} not found."
    save_tasks(filtered)
    return f"Task {task_id} deleted."

def get_pending_summary() -> str:
    tasks = load_tasks()
    pending = [t for t in tasks if not t["done"]]
    if not pending:
        return "No pending tasks."
    lines = []
    for t in pending:
        deadline = f" (due: {t['deadline']})" if t.get("deadline") else ""
        lines.append(f"- {t['title']}{deadline}")
    return "\n".join(lines)