import os
import subprocess
from ddgs import DDGS
import PyPDF2

def web_search(query: str, max_results: int = 5) -> str:
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        if not results:
            return "No results found."
        lines = []
        for i, r in enumerate(results, 1):
            lines.append(f"{i}. {r['title']}\n   {r['body']}\n   {r['href']}")
        return "\n\n".join(lines)
    except Exception as e:
        return f"Search failed: {e}"


def run_command(command: str) -> str:
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout.strip()
        error = result.stderr.strip()
        if output and error:
            return f"Output:\n{output}\n\nErrors:\n{error}"
        elif output:
            return output
        elif error:
            return f"Error:\n{error}"
        else:
            return "Command executed with no output."
    except subprocess.TimeoutExpired:
        return "Command timed out after 30 seconds."
    except Exception as e:
        return f"Failed to run command: {e}"


def read_file(path: str) -> str:
    path = path.strip().strip('"').strip("'")
    if not os.path.exists(path):
        return f"File not found: {path}"
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".pdf":
            with open(path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                pages = []
                for page in reader.pages:
                    pages.append(page.extract_text())
                return "\n\n".join(pages)
        else:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
    except Exception as e:
        return f"Failed to read file: {e}"


# personal facts store — simple key/value in a text file
FACTS_PATH = "pluto_facts.txt"

def remember_fact(fact: str) -> str:
    with open(FACTS_PATH, "a", encoding="utf-8") as f:
        f.write(fact.strip() + "\n")
    return f"Got it, I'll remember: {fact}"

def recall_facts(query: str = "") -> str:
    if not os.path.exists(FACTS_PATH):
        return "No personal facts saved yet."
    with open(FACTS_PATH, "r", encoding="utf-8") as f:
        facts = f.readlines()
    if not facts:
        return "No personal facts saved yet."
    if query:
        query_lower = query.lower()
        matched = [f.strip() for f in facts if query_lower in f.lower()]
        if not matched:
            return f"No facts found related to: {query}"
        return "\n".join(f"- {fact}" for fact in matched)
    return "\n".join(f"- {f.strip()}" for f in facts)

def clear_facts() -> str:
    if os.path.exists(FACTS_PATH):
        os.remove(FACTS_PATH)
    return "Personal facts cleared."