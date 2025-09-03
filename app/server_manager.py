# app/server_manager.py
import os
import shlex
import signal
import subprocess
import threading
from pathlib import Path

MODEL_PATH = os.path.expanduser("~/Ai/models/phi-2.Q4_K_M.gguf")
LLAMA_SERVER_BIN = os.path.expanduser("~/Ai/llama.cpp/build/bin/llama-server")
DEFAULT_PORT = 8080

_lock = threading.Lock()
_process = None


def is_running():
    global _process
    return _process is not None and _process.poll() is None


def start_server(port: int = DEFAULT_PORT, extra_args: str = ""):
    """Start llama-server as a subprocess. Returns PID or raises."""
    global _process
    with _lock:
        if is_running():
            return _process.pid

        if not Path(LLAMA_SERVER_BIN).exists():
            raise FileNotFoundError(f"llama-server binary not found at {LLAMA_SERVER_BIN}")
        if not Path(MODEL_PATH).exists():
            raise FileNotFoundError(f"model file not found at {MODEL_PATH}")

        cmd = f'{shlex.quote(LLAMA_SERVER_BIN)} -m {shlex.quote(MODEL_PATH)} -c 2048 -t 4 --port {port} {extra_args}'
        # Run detached so it stays even if main thread stops handling
        _process = subprocess.Popen(shlex.split(cmd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        return _process.pid


def stop_server():
    """Stop the llama-server subprocess if running."""
    global _process
    with _lock:
        if not is_running():
            return False
        try:
            _process.send_signal(signal.SIGINT)
            _process.wait(timeout=5)
        except Exception:
            _process.kill()
        finally:
            _process = None
        return True


def tail_output(max_lines=200):
    """Return last lines from the server stdout if available."""
    global _process
    if not is_running() or _process.stdout is None:
        return ""
    try:
        _process.stdout.flush()
    except Exception:
        pass
    try:
        # Read remaining output (non-blocking would be nicer but keep simple)
        data = _process.stdout.read().decode(errors="ignore")
    except Exception:
        data = ""
    return data[-max_lines * 200:]
