from datetime import datetime

_messages: list[dict] = []
_session_start = datetime.now()

def add_message(role: str, content: str):
    _messages.append({"role": role, "content": content})

def get_messages() -> list[dict]:
    return _messages.copy()

def clear_messages():
    global _session_start
    _messages.clear()
    _session_start = datetime.now()

def has_messages() -> bool:
    return len(_messages) > 0

def get_session_duration() -> str:
    delta = datetime.now() - _session_start
    mins = int(delta.total_seconds() // 60)
    return f"{mins} minute(s)"

def summarize_session(llm) -> str | None:
    if not _messages:
        return None

    conversation = "\n".join(
        f"{'User' if m['role'] == 'user' else 'PLUTO'}: {m['content']}"
        for m in _messages
    )

    from langchain_core.messages import HumanMessage
    prompt = (
        "Summarize this conversation in 2-3 concise sentences. "
        "Focus on key facts, decisions, and anything the user shared about themselves. "
        "Write it as a memory note for future reference.\n\n"
        f"{conversation}"
    )

    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content.strip()