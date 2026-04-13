import requests
import subprocess
import sys
import os

def is_ollama_running() -> bool:
    try:
        r = requests.get("http://localhost:11434", timeout=3)
        return r.status_code == 200
    except:
        return False

def is_model_available(model: str = "llama3.2") -> bool:
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=3)
        models = [m["name"] for m in r.json().get("models", [])]
        return any(model in m for m in models)
    except:
        return False

def try_start_ollama() -> bool:
    try:
        subprocess.Popen(
            ["ollama", "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        import time
        time.sleep(3)
        return is_ollama_running()
    except:
        return False

def check_health() -> tuple[bool, str]:
    # check if ollama is running
    if not is_ollama_running():
        # try starting it
        if not try_start_ollama():
            return False, (
                "Ollama is not running.\n\n"
                "Please install Ollama from https://ollama.com\n"
                "then run: ollama pull llama3.2"
            )

    # check if model is available
    if not is_model_available("llama3.2"):
        return False, (
            "Model not found.\n\n"
            "Please open a terminal and run:\n"
            "ollama pull llama3.2"
        )

    return True, "All systems go."