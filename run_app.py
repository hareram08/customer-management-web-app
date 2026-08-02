import os
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def get_free_port(start_port: int) -> int:
    for port in range(start_port, start_port + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise RuntimeError(f"No free port found starting from {start_port}")


def run(cmd: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> None:
    subprocess.Popen(cmd, cwd=cwd, stdout=sys.stdout, stderr=sys.stderr, env=env)


if __name__ == "__main__":
    fastapi_port = get_free_port(8000)
    streamlit_port = get_free_port(8501)
    env = os.environ.copy()
    env["API_BASE"] = f"http://127.0.0.1:{fastapi_port}"

    run([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(fastapi_port)], cwd=ROOT, env=env)
    time.sleep(3)
    run([sys.executable, "-m", "streamlit", "run", "app/streamlit_app.py", "--server.port", str(streamlit_port)], cwd=ROOT, env=env)
    print(f"Started FastAPI and Streamlit. Open http://127.0.0.1:{streamlit_port}")
