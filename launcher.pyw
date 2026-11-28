"""LocalCode 静默启动器（配合 pythonw.exe 运行，零黑框命令行，自动管端口）。"""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser

BASE_DIR = Path(__file__).resolve().parent
SERVER_SCRIPT = BASE_DIR / "server.py"
PORT_FILE = BASE_DIR / ".runtime_port"
DEFAULT_PORT = 8765


def is_localcode_alive(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=0.45) as resp:
            if resp.status != 200:
                return False
            data = json.loads(resp.read().decode("utf-8"))
            return bool(data.get("ok"))
    except Exception:
        return False


def find_free_port(preferred: int = DEFAULT_PORT) -> int:
    for candidate in range(preferred, preferred + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.settimeout(0.15)
            if probe.connect_ex(("127.0.0.1", candidate)) == 0:
                continue  # 端口已被占用
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind(("127.0.0.1", candidate))
                return candidate
            except OSError:
                continue
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def find_running_port() -> int | None:
    candidates = [DEFAULT_PORT]
    if PORT_FILE.exists():
        try:
            saved = int(PORT_FILE.read_text(encoding="utf-8").strip())
            if saved not in candidates:
                candidates.insert(0, saved)
        except Exception:
            pass
    for port in candidates:
        if is_localcode_alive(port):
            return port
    return None


def start_server_silently(port: int) -> None:
    exe_dir = Path(sys.executable).parent
    pythonw = exe_dir / "pythonw.exe"
    py_exe = str(pythonw if pythonw.exists() else sys.executable)

    creationflags = 0
    if os.name == "nt":
        creationflags = (
            getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
            | getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
        )

    subprocess.Popen(
        [py_exe, str(SERVER_SCRIPT), "--port", str(port), "--no-browser"],
        cwd=str(BASE_DIR),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
        close_fds=True,
    )
    PORT_FILE.write_text(str(port), encoding="utf-8")

    # 等待服务就绪（通常 < 0.3 秒）
    for _ in range(40):
        if is_localcode_alive(port):
            return
        time.sleep(0.1)


def open_app_window(url: str) -> None:
    # 优先用 Edge / Chrome 的独立应用窗口模式（--app），呈现原生桌面软件质感
    browser_candidates = [
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    ]
    for exe in browser_candidates:
        if exe.exists():
            subprocess.Popen(
                [str(exe), f"--app={url}", "--window-size=1380,860"],
                close_fds=True,
            )
            return

    for cmd in ("msedge", "chrome"):
        found = shutil.which(cmd)
        if found:
            subprocess.Popen([found, f"--app={url}", "--window-size=1380,860"], close_fds=True)
            return

    webbrowser.open(url)


def main() -> None:
    port = find_running_port()
    if port is None:
        port = find_free_port(DEFAULT_PORT)
        start_server_silently(port)
    open_app_window(f"http://127.0.0.1:{port}")


if __name__ == "__main__":
    main()
