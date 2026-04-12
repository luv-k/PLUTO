import os
import subprocess
from datetime import datetime
from core.tasks import get_pending_summary
from core.tools import recall_facts

# apps to open on startup — user can customize this
STARTUP_APPS = [
     "code",           # VS Code
     "start chrome",         # Chrome
    # "notepad",        # Notepad
]

def open_startup_apps():
    for app in STARTUP_APPS:
        try:
            subprocess.Popen(app, shell=True)
        except Exception:
            pass

def get_weather() -> str:
    try:
        import requests
        r = requests.get("https://wttr.in/?format=3", timeout=5)
        return r.text.strip()
    except:
        return "Weather unavailable."

def build_briefing(llm) -> str:
    now = datetime.now()
    date_str = now.strftime("%A, %B %d %Y")
    time_str = now.strftime("%I:%M %p")
    weather = get_weather()
    tasks = get_pending_summary()
    facts = recall_facts()

    context = (
        f"Date: {date_str}\n"
        f"Time: {time_str}\n"
        f"Weather: {weather}\n\n"
        f"Pending tasks:\n{tasks}\n\n"
        f"Personal facts about the user:\n{facts}"
    )

    from langchain_core.messages import HumanMessage, SystemMessage
    response = llm.invoke([
        SystemMessage(content=(
            "You are PLUTO, a sharp personal AI assistant. "
            "Give a warm but minimal morning briefing based on the context. "
            "Greet the user, mention the date and weather briefly, "
            "then list their pending tasks if any. "
            "Keep it under 5 sentences. Don't be overly cheerful."
        )),
        HumanMessage(content=context)
    ])
    return response.content.strip()