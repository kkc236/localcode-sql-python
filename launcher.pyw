"""LocalCode 静默启动器 v3.1：
- 零代理直连 http.client 探活（完全不受 Clash/v2ray 等系统代理影响）；
- 校验专属应用签名 app == "localcode"，绝不误连其他占用端口的服务；
- 使用 18765+ 专属高端口 + Windows SO_EXCLUSIVEADDRUSE 独占探测；
- 后台完全独立静默拉起 server.py，确认就绪后再以独立软件窗口打开并绕过本地代理。
"""

from __future__ import annotations

import ctypes
import datetime
import http.client
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import webbrowser

BASE_DIR = Path(__file__).resolve().parent
SERVER_SCRIPT = BASE_DIR / "server.py"
PORT_FILE = BASE_DIR / ".runtime_port"
LOG_FILE = BASE_DIR / ".launcher.log"
DEFAULT_PORT = 18765


def log(msg: str) -> None:
    try:
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(f"[{ts}] {msg}\n")
    except Exception:
        pass


def show_error_dialog(title: str, message: str) -> None:
    log(f"ERROR DIALOG: {title} - {message}")
    if os.name == "nt":
        try:
            ctypes.windll.user32.MessageBoxW(0, message, title, 0x10)
        except Exception:
            pass


def is_localcode_alive(port: int) -> bool:
    """直连 127.0.0.1（不走任何系统代理），并严格核对 app=='localcode'。"""
    conn = None
    try:
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=0.6)
        conn.request("GET", "/api/health")
        resp = conn.getresponse()
        if resp.status != 200:
            return False
        body = resp.read().decode("utf-8", errors="ignore")
        data = json.loads(body)
        return bool(data.get("ok")) and data.get("app") == "localcode"
    except Exception:
        return False
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


def is_port_truly_free(port: int) -> bool:
    """用 Windows SO_EXCLUSIVEADDRUSE + 双地址探测，100% 确认端口无任何进程占用。"""
    for host in ("127.0.0.1", "0.0.0.0"):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            if os.name == "nt" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            sock.bind((host, port))
        except OSError:
            return False
        finally:
            sock.close()
    return True


def find_free_port(preferred: int = DEFAULT_PORT) -> int:
    for candidate in range(preferred, preferred + 40):
        if is_port_truly_free(candidate):
            return candidate
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def find_running_port() -> int | None:
    candidates: list[int] = []
    if PORT_FILE.exists():
        try:
            saved = int(PORT_FILE.read_text(encoding="utf-8").strip())
            candidates.append(saved)
        except Exception:
            pass
    for p in range(DEFAULT_PORT, DEFAULT_PORT + 6):
        if p not in candidates:
            candidates.append(p)
    for port in candidates:
        if is_localcode_alive(port):
            return port
    return None


def start_server_silently(port: int) -> bool:
    exe_dir = Path(sys.executable).parent
    pythonw = exe_dir / "pythonw.exe"
    py_exe = str(pythonw if pythonw.exists() else sys.executable)

    creationflags = 0
    if os.name == "nt":
        creationflags = (
            getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
            | getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
        )

    log(f"Starting server on port {port} via {py_exe}")
    err_log = (BASE_DIR / ".server_stderr.log").open("ab")
    try:
        subprocess.Popen(
            [py_exe, str(SERVER_SCRIPT), "--port", str(port), "--no-browser"],
            cwd=str(BASE_DIR),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=err_log,
            creationflags=creationflags,
            close_fds=True,
        )
    finally:
        err_log.close()

    # 严格等待专属 LocalCode 后端就绪（最多 6 秒，正常 < 0.3 秒）
    for _ in range(60):
        if is_localcode_alive(port):
            PORT_FILE.write_text(str(port), encoding="utf-8")
            log(f"Server ready on port {port}")
            return True
        time.sleep(0.1)

    log(f"Server failed to become ready on port {port}")
    return False


def open_app_window(url: str) -> None:
    # 独立软件窗口模式 + 显式绕过本地代理，彻底杜绝 Clash 等代理拦截 127.0.0.1
    app_args = [
        f"--app={url}",
        "--window-size=1380,860",
        "--proxy-bypass-list=127.0.0.1;localhost",
    ]
    browser_candidates = [
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    ]
    for exe in browser_candidates:
        if exe.exists():
            subprocess.Popen([str(exe), *app_args], close_fds=True)
            return

    for cmd in ("msedge", "chrome"):
        found = shutil.which(cmd)
        if found:
            subprocess.Popen([found, *app_args], close_fds=True)
            return

    webbrowser.open(url)


def main(open_window: bool = True) -> int:
    port = find_running_port()
    if port is None:
        port = find_free_port(DEFAULT_PORT)
        ok = start_server_silently(port)
        if not ok:
            show_error_dialog(
                "LocalCode 启动失败",
                f"无法在端口 {port} 启动本地刷题后端，请检查目录中的 .launcher.log 和 .server_stderr.log。",
            )
            return 1
    else:
        PORT_FILE.write_text(str(port), encoding="utf-8")
        log(f"Reusing running LocalCode server on port {port}")

    url = f"http://127.0.0.1:{port}"
    if open_window:
        open_app_window(url)
    return port


if __name__ == "__main__":
    no_win = "--server-only" in sys.argv
    main(open_window=not no_win)
