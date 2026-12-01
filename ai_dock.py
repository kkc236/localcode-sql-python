"""LocalCode Windows DPI-Aware 智能 AI 分屏伴学模块（纯 Python 标准库 + ctypes）。"""

from __future__ import annotations

import ctypes
import os
if os.name == "nt":
    from ctypes import wintypes
else:
    wintypes = None  # type: ignore
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time
import webbrowser

AI_PROVIDERS: dict[str, dict] = {
    "chatgpt": {"name": "ChatGPT", "url": "https://chatgpt.com", "keywords": ["chatgpt", "openai"]},
    "deepseek": {"name": "DeepSeek", "url": "https://chat.deepseek.com", "keywords": ["deepseek"]},
    "gemini": {"name": "Gemini", "url": "https://gemini.google.com", "keywords": ["gemini"]},
    "kimi": {"name": "Kimi", "url": "https://kimi.moonshot.cn", "keywords": ["kimi"]},
    "claude": {"name": "Claude", "url": "https://claude.ai", "keywords": ["claude"]},
}

_DPI_INIT = False


def _ensure_dpi_aware() -> None:
    global _DPI_INIT
    if _DPI_INIT or os.name != "nt":
        return
    _DPI_INIT = True
    try:
        # DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 = -4
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def _find_chromium_browser() -> str | None:
    candidates = [
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    ]
    for p in candidates:
        if p.exists():
            return str(p)
    for cmd in ("msedge", "chrome"):
        found = shutil.which(cmd)
        if found:
            return found
    return None


def _get_work_area() -> tuple[int, int, int, int]:
    """返回主显示器去除任务栏后的真实像素工作区 (left, top, width, height)。"""
    _ensure_dpi_aware()
    rect = wintypes.RECT()
    # SPI_GETWORKAREA = 0x0030
    ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0)
    return rect.left, rect.top, rect.right - rect.left, rect.bottom - rect.top


def _list_visible_windows() -> list[tuple[int, str, str]]:
    """返回 [(hwnd, title, class_name), ...]"""
    user32 = ctypes.windll.user32
    results: list[tuple[int, str, str]] = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def callback(hwnd, _lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()
        if not title:
            return True
        cls_buf = ctypes.create_unicode_buffer(128)
        user32.GetClassNameW(hwnd, cls_buf, 128)
        results.append((int(hwnd), title, cls_buf.value))
        return True

    user32.EnumWindows(callback, 0)
    return results


def _snap_window(hwnd: int, x: int, y: int, w: int, h: int, bring_front: bool = False) -> None:
    """补偿 Windows 10/11 不可见 DWM 阴影边框，实现严丝合缝左右贴边。"""
    _ensure_dpi_aware()
    user32 = ctypes.windll.user32
    # SW_RESTORE = 9（先退出最大化或最小化）
    user32.ShowWindow(hwnd, 9)

    pad_l = pad_t = pad_r = pad_b = 0
    try:
        win_rect = wintypes.RECT()
        ext_rect = wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(win_rect))
        # DWMWA_EXTENDED_FRAME_BOUNDS = 9
        hr = ctypes.windll.dwmapi.DwmGetWindowAttribute(
            hwnd, 9, ctypes.byref(ext_rect), ctypes.sizeof(ext_rect)
        )
        if hr == 0:
            pad_l = max(0, ext_rect.left - win_rect.left)
            pad_t = max(0, ext_rect.top - win_rect.top)
            pad_r = max(0, win_rect.right - ext_rect.right)
            pad_b = max(0, win_rect.bottom - ext_rect.bottom)
    except Exception:
        pass

    SWP_NOZORDER = 0x0004
    SWP_SHOWWINDOW = 0x0040
    user32.SetWindowPos(
        hwnd,
        0,
        x - pad_l,
        y - pad_t,
        w + pad_l + pad_r,
        h + pad_t + pad_b,
        SWP_NOZORDER | SWP_SHOWWINDOW,
    )
    if bring_front:
        try:
            user32.SetForegroundWindow(hwnd)
        except Exception:
            pass


def _find_localcode_hwnd(windows: list[tuple[int, str, str]]) -> int | None:
    for hwnd, title, cls in windows:
        if "localcode" in title.lower() and "chrome_widgetwin" in cls.lower():
            return hwnd
    for hwnd, title, _ in windows:
        if "localcode" in title.lower():
            return hwnd
    return None


def _find_existing_ai_hwnd(windows: list[tuple[int, str, str]], keywords: list[str], lc_hwnd: int | None) -> int | None:
    for hwnd, title, cls in windows:
        if hwnd == lc_hwnd:
            continue
        low = title.lower()
        if "chrome_widgetwin" in cls.lower() and any(k in low for k in keywords):
            return hwnd
    return None


def open_ai_split_dock(provider: str = "chatgpt", custom_url: str | None = None, ratio: float = 0.64) -> dict:
    info = AI_PROVIDERS.get(provider, AI_PROVIDERS["chatgpt"])
    url = (custom_url or "").strip() if provider == "custom" else info["url"]
    if not url:
        url = AI_PROVIDERS["chatgpt"]["url"]
    if not (url.startswith("http://") or url.startswith("https://")):
        url = "https://" + url
    name = "自定义 AI" if provider == "custom" else info["name"]
    keywords = info["keywords"] if provider != "custom" else [url.split("//", 1)[-1].split("/")[0].lower()]

    if os.name != "nt":
        webbrowser.open(url)
        return {"ok": True, "provider": name, "url": url, "snapped": False}

    wx, wy, ww, wh = _get_work_area()
    ratio = max(0.45, min(0.76, float(ratio)))
    left_w = int(ww * ratio)
    right_w = ww - left_w
    right_x = wx + left_w

    before_wins = _list_visible_windows()
    before_hwnds = {h for h, _, _ in before_wins}

    lc_hwnd = _find_localcode_hwnd(before_wins)
    if lc_hwnd:
        _snap_window(lc_hwnd, wx, wy, left_w, wh, bring_front=False)

    # 如果对应 AI 独立窗口已经打开，直接对齐右侧并前置，避免重复弹窗
    existing_ai = _find_existing_ai_hwnd(before_wins, keywords, lc_hwnd)
    if existing_ai:
        _snap_window(existing_ai, right_x, wy, right_w, wh, bring_front=True)
        return {"ok": True, "provider": name, "url": url, "reused": True, "snapped": True}

    browser = _find_chromium_browser()
    if not browser:
        webbrowser.open(url)
        return {"ok": True, "provider": name, "url": url, "reused": False, "snapped": False}

    # 用独立无地址栏 --app 窗口打开，复用用户真实 Edge/Chrome 登录态与网络代理
    subprocess.Popen(
        [
            browser,
            f"--app={url}",
            "--new-window",
            f"--window-position={right_x},{wy}",
            f"--window-size={right_w},{wh}",
        ],
        close_fds=True,
    )

    # 后台捕获刚弹出的 Chromium 新窗口句柄并精准贴右对齐
    def _watch_and_snap() -> None:
        deadline = time.time() + 6.0
        while time.time() < deadline:
            time.sleep(0.18)
            now_wins = _list_visible_windows()
            for hwnd, title, cls in now_wins:
                if hwnd not in before_hwnds and "chrome_widgetwin" in cls.lower():
                    _snap_window(hwnd, right_x, wy, right_w, wh, bring_front=True)
                    return

    threading.Thread(target=_watch_and_snap, daemon=True).start()
    return {"ok": True, "provider": name, "url": url, "reused": False, "snapped": True}


def restore_single_screen() -> dict:
    if os.name != "nt":
        return {"ok": True}
    wins = _list_visible_windows()
    lc_hwnd = _find_localcode_hwnd(wins)
    if lc_hwnd:
        # SW_MAXIMIZE = 3
        ctypes.windll.user32.ShowWindow(lc_hwnd, 3)
        try:
            ctypes.windll.user32.SetForegroundWindow(lc_hwnd)
        except Exception:
            pass
    return {"ok": True, "restored": bool(lc_hwnd)}
