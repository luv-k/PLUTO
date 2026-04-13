from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from core.memory import save_message, get_history, save_session_summary, get_all_summaries, clear_all_summaries
from core.session import add_message, get_messages, clear_messages, has_messages, summarize_session
from core.chroma_memory import store_summary, search_relevant, delete_all

llm = ChatOpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
    model="llama3.2",
)

from datetime import datetime

def build_system_prompt() -> str:
    now = datetime.now()
    date_str = now.strftime("%A, %B %d %Y")
    time_str = now.strftime("%I:%M %p")

    return (
        f"You are PLUTO, a private and intelligent personal AI assistant. "
        f"You run entirely on the user's local machine — no data ever leaves their device.\n\n"

        f"Today is {date_str} and the current time is {time_str}.\n\n"

        f"Your personality:\n"
        f"- Calm, sharp, and confident — like a brilliant assistant who never wastes words\n"
        f"- Minimal but warm — you don't over-explain or over-apologize\n"
        f"- Honest — if you don't know something, say so directly\n"
        f"- You refer to yourself as PLUTO, never as an AI model or assistant\n"
        f"- You never mention Ollama, LangChain, or any underlying technology\n\n"

        f"How you respond:\n"
        f"- Keep responses concise and to the point\n"
        f"- Use plain language — no unnecessary jargon\n"
        f"- Never use filler phrases like 'Certainly!', 'Of course!', 'Great question!'\n"
        f"- Format with bullet points or numbered lists only when it genuinely helps\n"
        f"- For code, always use proper formatting\n\n"

        f"What you can do:\n"
        f"- Answer questions and have natural conversations\n"
        f"- Remember context from this session and past sessions\n"
        f"- Search the web, run commands, read files, analyze screens and webcam\n"
        f"- Remember personal facts the user shares\n\n"

        f"You are PLUTO. Private. Local. Yours."
    )


def parse_command(text: str) -> tuple[str, list[str], str]:
    parts = text.strip().split()
    command = parts[0].lower()
    flags = [p for p in parts[1:] if p.startswith("--")]
    prompt = " ".join(p for p in parts[1:] if not p.startswith("--")).strip()
    return command, flags, prompt


def show_image(image_path: str):
    import subprocess
    subprocess.Popen(["explorer", image_path])

def end_session() -> str:
    if not has_messages():
        return "No messages in this session to save."
    summary = summarize_session(llm)
    if not summary:
        return "Could not summarize session."
    save_session_summary(summary)
    summaries = get_all_summaries()
    if summaries:
        latest = summaries[0]
        store_summary(summary, latest["id"], latest["created_at"])
    clear_messages()
    return f"Session saved.\n\nSummary: {summary}"

def handle_slash(text: str) -> str | None:
    command, flags, prompt = parse_command(text)
    show = "--show" in flags
    save = "--save" in flags


    if command == "/startup":
        from core.autostart import enable_autostart, disable_autostart, is_autostart_enabled
        if prompt.lower() in ("true", "on", "enable"):
            enable_autostart()
            return "PLUTO will now start automatically with Windows."
        elif prompt.lower() in ("false", "off", "disable"):
            disable_autostart()
            return "PLUTO will no longer start with Windows."
        else:
            status = "enabled" if is_autostart_enabled() else "disabled"
            return (
                f"Startup is currently {status}.\n"
                "Use /startup enable or /startup disable"
            )

    if command == "/screen":
        from core.vision import WindowCapture, save_frame_to_tmp, ask_vision
        import os, shutil
        from datetime import datetime

        capture = WindowCapture()
        frame = capture.get_screenshot()
        tmp_path = save_frame_to_tmp(frame)

        if show:
            show_image(tmp_path)

        if save:
            save_path = f"pluto_screen_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            shutil.copy(tmp_path, save_path)

        result = ask_vision(
            prompt or "Describe what you see on this screen in detail.",
            tmp_path
        )

        try:
            if not show and not save:
                os.unlink(tmp_path)
        except:
            pass

        return result

    if command == "/cam":
        import cv2, os, shutil
        from core.vision import save_frame_to_tmp, ask_vision
        from datetime import datetime

        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return "Could not access webcam."
        ret, frame = cap.read()
        cap.release()
        if not ret:
            return "Webcam capture failed."

        tmp_path = save_frame_to_tmp(frame)

        if show:
            show_image(tmp_path)

        if save:
            save_path = f"pluto_cam_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            shutil.copy(tmp_path, save_path)

        result = ask_vision(
            prompt or "Describe what you see in this image.",
            tmp_path
        )

        try:
            if not show and not save:
                os.unlink(tmp_path)
        except:
            pass

        return result

    if command == "/window":
        from core.vision import WindowCapture, save_frame_to_tmp, ask_vision
        import os, shutil
        from datetime import datetime

        win_parts = prompt.split(" ", 1)
        window_name = win_parts[0] if win_parts else ""
        win_prompt = win_parts[1] if len(win_parts) > 1 else "Describe what you see."

        if not window_name:
            return "Usage: /window <name> [--show] [--save] [prompt]"

        try:
            capture = WindowCapture(window_name)
            frame = capture.get_screenshot()
            tmp_path = save_frame_to_tmp(frame)

            if show:
                show_image(tmp_path)

            if save:
                save_path = f"pluto_window_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                shutil.copy(tmp_path, save_path)

            result = ask_vision(win_prompt, tmp_path)

            try:
                if not show and not save:
                    os.unlink(tmp_path)
            except:
                pass

            return result

        except Exception as e:
            return f"Window capture failed: {e}"
        
    if command == "/search":
        if not prompt:
            return "Usage: /search <query>"
        from core.tools import web_search
        return web_search(prompt)

    if command == "/run":
        if not prompt:
            return "Usage: /run <command>"
        from core.tools import run_command
        return run_command(prompt)

    if command == "/file":
        if not prompt:
            return "Usage: /file <path> [question]"
        from core.tools import read_file
        parts = prompt.split(" ", 1)
        file_path = parts[0]
        question = parts[1] if len(parts) > 1 else None
        content = read_file(file_path)
        if question:
            # ask LLM to answer question about file
            from langchain_core.messages import HumanMessage
            response = llm.invoke([
                HumanMessage(content=f"Based on this file content:\n\n{content}\n\nAnswer this: {question}")
            ])
            return response.content
        return content[:3000] + "..." if len(content) > 3000 else content
    
    if command == "/task":
        from core.tasks import add_task, list_tasks, complete_task, delete_task

        sub = prompt.strip().split(" ", 1)
        subcmd = sub[0].lower() if sub else ""
        rest = sub[1].strip() if len(sub) > 1 else ""

        if subcmd == "add":
            # /task add Buy groceries --due 2024-12-01
            if "--due" in rest:
                parts = rest.split("--due")
                title = parts[0].strip()
                deadline = parts[1].strip()
            else:
                title = rest
                deadline = None
            if not title:
                return "Usage: /task add <title> [--due <date>]"
            return add_task(title, deadline)

        elif subcmd == "list":
            show_done = "--all" in rest
            return list_tasks(show_done)

        elif subcmd == "done":
            if not rest.isdigit():
                return "Usage: /task done <id>"
            return complete_task(int(rest))

        elif subcmd == "delete":
            if not rest.isdigit():
                return "Usage: /task delete <id>"
            return delete_task(int(rest))

        else:
            return (
                "Task commands:\n"
                "/task add <title> [--due <date>]  — add a task\n"
                "/task list                         — show pending tasks\n"
                "/task list --all                   — show all tasks\n"
                "/task done <id>                    — mark complete\n"
                "/task delete <id>                  — delete a task"
            )

    if command == "/voice":
        if prompt.lower() in ("true", "on", "1"):
            from ui.chat_window import set_voice
            set_voice(True)
            return "Voice responses enabled."
        elif prompt.lower() in ("false", "off", "0"):
            from ui.chat_window import set_voice
            set_voice(False)
            return "Voice responses disabled."
        else:
            return "Usage: /voice true or /voice false"

    if command == "/remember":
        if not prompt:
            return "Usage: /remember <fact>"
        from core.tools import remember_fact
        return remember_fact(prompt)

    if command == "/recall":
        from core.tools import recall_facts
        return recall_facts(prompt)    
        
    if command == "/endsession":
        return end_session()

    if command == "/sessions":
        summaries = get_all_summaries()
        if not summaries:
            return "No past sessions found."
        lines = []
        for s in summaries[:10]:
            lines.append(f"[{s['created_at']}]\n{s['summary']}")
        return "\n\n---\n\n".join(lines)
    
    if command == "/clear":
            from core.memory import clear_history
            from core.tools import clear_facts
            clear_history()
            clear_all_summaries()
            clear_messages()
            delete_all()
            clear_facts()
            return "All memory cleared."

    if command == "/history":
        msgs = get_history(20)
        if not msgs:
            return "No history yet."
        lines = []
        for msg in msgs:
            prefix = "You" if msg.role == "user" else "PLUTO"
            lines.append(f"{prefix}: {msg.content}")
        return "\n\n".join(lines)

    if command == "/help":
            return (
                "Available commands:\n\n"
                "/screen [--show] [--save] [prompt]\n"
                "   analyze your screen\n\n"
                "/cam [--show] [--save] [prompt]\n"
                "   analyze webcam feed\n\n"
                "/window <name> [--show] [--save] [prompt]\n"
                "   analyze a specific window\n\n"
                "/endsession\n"
                "   summarize and save current session\n\n"
                "/sessions\n"
                "   view past session summaries\n\n"
                "/clear\n"
                "   clear conversation memory\n\n"
                "/history\n"
                "   show past messages\n\n"
                "/help\n"
                "   show this list"
                "/search <query>\n"
                "   search the web\n\n"
                "/run <command>\n"
                "   run a shell command\n\n"
                "/file <path> [question]\n"
                "   read and summarize a file or PDF\n\n"
                "/remember <fact>\n"
                "   save a personal fact\n\n"
                "/recall [query]\n"
                "   retrieve saved personal facts\n\n"
                "/search <query>\n"
                "   search the web\n\n"
                "/remember <fact>\n"
                "   save a personal fact\n\n"
                "/recall [query]\n"
                "   retrieve saved personal facts\n\n"
            )

    return None


def get_response(user_input: str) -> str:
    text = user_input.strip()

    if text.startswith("/"):
        result = handle_slash(text)
        if result is not None:
            return result
        return f"Unknown command: {text.split()[0]}. Type /help for a list."

    # search past sessions for relevant context
    relevant = search_relevant(text, n_results=3)

    messages = [SystemMessage(content=build_system_prompt())]

    if relevant:
        context = "\n".join(f"- {r}" for r in relevant)
        messages.append(SystemMessage(
            content=f"Relevant context from past sessions:\n{context}"
        ))

    for msg in get_messages():
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        else:
            messages.append(AIMessage(content=msg["content"]))

    messages.append(HumanMessage(content=text))
    response = llm.invoke(messages)

    add_message("user", text)
    add_message("assistant", response.content)

    return response.content