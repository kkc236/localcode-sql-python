"""LocalCode 3.0：本地零依赖 10 天 SQL + Python 沉浸式学习与判题服务。"""

from __future__ import annotations

import argparse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import os
from pathlib import Path
import re
import socket
import sqlite3
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser

from ai_dock import AI_PROVIDERS, open_ai_split_dock, restore_single_screen

BASE_DIR = Path(__file__).resolve().parent
PROBLEMS_FILE = BASE_DIR / "problems.json"
PROGRESS_FILE = BASE_DIR / "progress.json"
INDEX_FILE = BASE_DIR / "index.html"
SLIDES_CACHE_DIR = BASE_DIR / "slides_cache"
PPT_SOURCE_DIR = (
    BASE_DIR / "slides"
    if (BASE_DIR / "slides").exists()
    else BASE_DIR.parent / "sql-python-tutorial" / "slides"
)

DATA_LOCK = threading.Lock()

PYTHON_HARNESS = r"""
import contextlib
import io
import json
import sys
import time
import traceback

payload = json.loads(sys.stdin.read())
code = payload["code"]
entry_func = payload["entry_func"]
test_cases = payload["test_cases"]
validator = payload.get("validator", "exact")

def validate(actual, expected, tc_args):
    if validator == "unordered_list":
        try:
            return sorted(actual) == sorted(expected)
        except Exception:
            return False
    if validator == "anagram_groups":
        try:
            a = sorted([sorted(g) for g in actual])
            e = sorted([sorted(g) for g in expected])
            return a == e
        except Exception:
            return False
    if validator == "topo_sort":
        n, deps = tc_args[0], tc_args[1]
        if expected == []:
            return actual == []
        if not isinstance(actual, list) or len(actual) != n or set(actual) != set(range(n)):
            return False
        pos = {node: i for i, node in enumerate(actual)}
        return all(pos[u] < pos[v] for u, v in deps)
    return actual == expected

namespace = {}
try:
    compiled = compile(code, "<你的代码>", "exec")
    exec(compiled, namespace)
except Exception:
    print(json.dumps({
        "status": "compile_error",
        "error": traceback.format_exc(),
        "results": []
    }, ensure_ascii=False))
    sys.exit(0)

if entry_func not in namespace or not callable(namespace[entry_func]):
    print(json.dumps({
        "status": "compile_error",
        "error": f"找不到函数 `{entry_func}`，请保留题目默认的函数名定义。",
        "results": []
    }, ensure_ascii=False))
    sys.exit(0)

fn = namespace[entry_func]
results = []
all_passed = True
t0_all = time.perf_counter()

for idx, tc in enumerate(test_cases, start=1):
    args = json.loads(json.dumps(tc["args"]))
    expected = tc["expected"]
    buf = io.StringIO()
    t0 = time.perf_counter()
    try:
        with contextlib.redirect_stdout(buf):
            actual = fn(*args)
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        passed = validate(actual, expected, tc["args"])
        if not passed:
            all_passed = False
        results.append({
            "case": idx,
            "passed": passed,
            "input": tc["args"],
            "expected": expected,
            "actual": actual,
            "stdout": buf.getvalue(),
            "error": None,
            "elapsed_ms": elapsed_ms,
        })
    except Exception:
        all_passed = False
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        results.append({
            "case": idx,
            "passed": False,
            "input": tc["args"],
            "expected": expected,
            "actual": None,
            "stdout": buf.getvalue(),
            "error": traceback.format_exc(),
            "elapsed_ms": elapsed_ms,
        })

total_ms = round((time.perf_counter() - t0_all) * 1000, 2)
print(json.dumps({
    "status": "accepted" if all_passed else "wrong_answer",
    "error": None,
    "elapsed_ms": total_ms,
    "results": results,
}, ensure_ascii=False, default=repr))
"""


def load_bank() -> dict:
    with DATA_LOCK:
        return json.loads(PROBLEMS_FILE.read_text(encoding="utf-8"))


def save_bank(bank: dict) -> None:
    with DATA_LOCK:
        PROBLEMS_FILE.write_text(json.dumps(bank, ensure_ascii=False, indent=2), encoding="utf-8")


def load_progress() -> dict:
    with DATA_LOCK:
        default = {"solved": [], "drafts": {}}
        if not PROGRESS_FILE.exists():
            return default
        try:
            data = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
            data.setdefault("solved", [])
            data.setdefault("drafts", {})
            return data
        except Exception:
            return default


def save_progress(progress: dict) -> None:
    with DATA_LOCK:
        PROGRESS_FILE.write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")


def resolve_tables(bank: dict, problem: dict) -> list[dict]:
    if "tables" in problem and problem["tables"]:
        return problem["tables"]
    dataset_key = problem.get("dataset")
    if dataset_key:
        return bank.get("shared_datasets", {}).get(dataset_key, [])
    return []


def slide_sort_key(path: Path) -> int:
    m = re.search(r"(\d+)", path.stem)
    return int(m.group(1)) if m else 0


def list_day_slides(cache_dir_name: str) -> list[str]:
    folder = SLIDES_CACHE_DIR / cache_dir_name
    if not folder.exists():
        return []
    files = sorted(folder.glob("*.png"), key=slide_sort_key)
    if not files:
        files = sorted(folder.glob("*.PNG"), key=slide_sort_key)
    return [f"/api/slide-img/{cache_dir_name}/{urllib.parse.quote(f.name)}" for f in files]


def build_memory_db(tables: list[dict]) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    for tbl in tables:
        cur.executescript(tbl["ddl"])
        cols = tbl["columns"]
        placeholders = ", ".join(["?"] * len(cols))
        col_list = ", ".join(cols)
        cur.executemany(
            f"INSERT INTO {tbl['name']} ({col_list}) VALUES ({placeholders})",
            tbl["rows"],
        )
    conn.commit()
    return conn


def normalize_cell(val):
    if val is None:
        return None
    if isinstance(val, bool):
        return val
    if isinstance(val, (int, float)):
        if math.isnan(val) or math.isinf(val):
            return str(val)
        return round(float(val), 4)
    return str(val)


def rows_match(actual_rows: list[list], expected_rows: list[list], order_sensitive: bool) -> bool:
    norm_a = [tuple(normalize_cell(c) for c in row) for row in actual_rows]
    norm_e = [tuple(normalize_cell(c) for c in row) for row in expected_rows]
    if len(norm_a) != len(norm_e):
        return False
    if order_sensitive:
        return norm_a == norm_e
    key_fn = lambda r: tuple((c is not None, str(c)) for c in r)
    return sorted(norm_a, key=key_fn) == sorted(norm_e, key=key_fn)


def diagnose_sql_error(sql: str, err_msg: str) -> str | None:
    tips = []
    if any(ch in sql for ch in ("‘", "’", "“", "”")):
        tips.append("检测到中文引号，请切换为英文单引号 ' '。")
    if "no such column" in err_msg.lower():
        tips.append("「找不到列」常见原因：① 字段名拼写有误；② 把 SELECT 的别名写进了 WHERE（WHERE 先于 SELECT 执行）；③ 字符串忘了加英文单引号。")
    if "syntax error" in err_msg.lower():
        tips.append("语法错误：请检查是否漏了英文逗号、关键字拼写或括号未闭合。")
    if "= NULL" in sql.upper() or "!= NULL" in sql.upper():
        tips.append("判断空值请使用 IS NULL / IS NOT NULL。")
    return " ".join(tips) if tips else None


def judge_sql(bank: dict, problem: dict, user_sql: str, mode: str = "submit") -> dict:
    sql_clean = user_sql.strip()
    if not sql_clean:
        return {"status": "error", "error": "请输入 SQL 语句后再运行。"}

    tables = resolve_tables(bank, problem)
    t0 = time.perf_counter()
    conn_user = build_memory_db(tables)
    try:
        cur = conn_user.cursor()
        cur.execute(sql_clean)
        actual_headers = [d[0] for d in cur.description] if cur.description else []
        actual_rows = [list(r) for r in cur.fetchall()]
    except sqlite3.Error as exc:
        return {
            "status": "error",
            "error": str(exc),
            "friendly_tip": diagnose_sql_error(sql_clean, str(exc)),
            "elapsed_ms": round((time.perf_counter() - t0) * 1000, 2),
        }
    finally:
        conn_user.close()
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    conn_ref = build_memory_db(tables)
    try:
        cur_ref = conn_ref.cursor()
        cur_ref.execute(problem["solution"])
        expected_headers = [d[0] for d in cur_ref.description] if cur_ref.description else []
        expected_rows = [list(r) for r in cur_ref.fetchall()]
    finally:
        conn_ref.close()

    warning_tip = (
        "提醒：SQLite 兼容 ==，但 PostgreSQL / MySQL 判等只能写单个 =，建议养成写单个 = 的习惯。"
        if "==" in sql_clean
        else None
    )

    if mode == "run":
        return {
            "status": "ran",
            "elapsed_ms": elapsed_ms,
            "actual": {"headers": actual_headers, "rows": actual_rows},
            "expected": {"headers": expected_headers, "rows": expected_rows},
            "warning_tip": warning_tip,
        }

    order_sensitive = bool(problem.get("order_sensitive", True))
    check_cols = bool(problem.get("check_column_names", False))
    data_ok = rows_match(actual_rows, expected_rows, order_sensitive=order_sensitive)
    cols_ok = (
        [h.lower() for h in actual_headers] == [h.lower() for h in expected_headers]
        if check_cols
        else len(actual_headers) == len(expected_headers)
    )

    if data_ok and cols_ok:
        return {
            "status": "accepted",
            "elapsed_ms": elapsed_ms,
            "actual": {"headers": actual_headers, "rows": actual_rows},
            "expected": {"headers": expected_headers, "rows": expected_rows},
            "warning_tip": warning_tip,
        }

    diff_reason = "输出内容与预期不完全一致，请对照下方左右两表排查。"
    if data_ok and not cols_ok:
        diff_reason = f"数据行正确，但本题要求列名为 {expected_headers}，当前为 {actual_headers}。"
    elif not data_ok and order_sensitive and rows_match(actual_rows, expected_rows, order_sensitive=False):
        diff_reason = "数据行内容一致，但排序顺序不符，请检查 ORDER BY 字段与 ASC / DESC。"
    elif len(actual_rows) != len(expected_rows):
        diff_reason = f"行数不符：当前返回 {len(actual_rows)} 行，预期 {len(expected_rows)} 行。"

    return {
        "status": "wrong_answer",
        "elapsed_ms": elapsed_ms,
        "diff_reason": diff_reason,
        "actual": {"headers": actual_headers, "rows": actual_rows},
        "expected": {"headers": expected_headers, "rows": expected_rows},
        "warning_tip": warning_tip,
    }


def judge_python(problem: dict, user_code: str) -> dict:
    if not user_code.strip():
        return {"status": "compile_error", "error": "请先编写 Python 代码后再运行。", "results": []}

    payload = {
        "code": user_code,
        "entry_func": problem["entry_func"],
        "test_cases": problem["test_cases"],
        "validator": problem.get("validator", "exact"),
    }
    try:
        proc = subprocess.run(
            [sys.executable, "-c", PYTHON_HARNESS],
            input=json.dumps(payload, ensure_ascii=False),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=3.5,
        )
    except subprocess.TimeoutExpired:
        return {
            "status": "timeout",
            "error": "运行超时（超过 3.5 秒），请检查是否存在死循环。",
            "results": [],
        }

    if proc.returncode != 0 or not proc.stdout.strip():
        return {"status": "compile_error", "error": proc.stderr or "Python 执行器异常退出。", "results": []}

    return json.loads(proc.stdout)


class TrainerHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        return

    def _send_json(self, data: dict, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        raw_path = self.path.split("?")[0]
        if raw_path in ("/", "/index.html"):
            html = INDEX_FILE.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(html)
            return

        if raw_path == "/api/problems":
            bank = load_bank()
            progress = load_progress()
            days_out = []
            for d in bank.get("days", []):
                item = dict(d)
                slides = list_day_slides(d.get("cache_dir", f"day{d['day']:02d}"))
                ppt_path = PPT_SOURCE_DIR / d.get("ppt_file", "")
                item["slides"] = slides
                item["slide_count"] = len(slides)
                item["ppt_exists"] = ppt_path.exists()
                days_out.append(item)

            enriched = []
            for p in bank.get("problems", []):
                item = dict(p)
                if item.get("type") == "sql":
                    item["tables"] = resolve_tables(bank, item)
                enriched.append(item)

            self._send_json(
                {
                    "days": days_out,
                    "problems": enriched,
                    "solved": progress.get("solved", []),
                    "drafts": progress.get("drafts", {}),
                }
            )
            return

        if raw_path.startswith("/api/slide-img/"):
            rel = urllib.parse.unquote(raw_path[len("/api/slide-img/"):])
            parts = Path(rel).parts
            if len(parts) != 2 or ".." in parts:
                self._send_json({"error": "Invalid path"}, status=400)
                return
            img_path = (SLIDES_CACHE_DIR / parts[0] / parts[1]).resolve()
            if not str(img_path).startswith(str(SLIDES_CACHE_DIR.resolve())) or not img_path.exists():
                self._send_json({"error": "Slide not found"}, status=404)
                return
            data = img_path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "max-age=3600")
            self.end_headers()
            self.wfile.write(data)
            return

        if raw_path == "/api/health":
            self._send_json({
                "ok": True,
                "app": "localcode",
                "version": "3.1",
                "pid": os.getpid(),
                "port": self.server.server_port,
                "python": sys.version.split()[0],
                "sqlite": sqlite3.sqlite_version,
            })
            return

        self._send_json({"error": "Not Found"}, status=404)

    def do_POST(self) -> None:
        raw_path = self.path.split("?")[0]
        try:
            body = self._read_json_body()
        except Exception as exc:
            self._send_json({"error": f"无效 JSON: {exc}"}, status=400)
            return

        if raw_path == "/api/open-ai-dock":
            provider = str(body.get("provider", "chatgpt"))
            custom_url = body.get("url")
            ratio = float(body.get("ratio", 0.64))
            try:
                result = open_ai_split_dock(provider=provider, custom_url=custom_url, ratio=ratio)
                self._send_json(result)
            except Exception as exc:
                self._send_json({"error": f"打开 AI 分屏失败: {exc}"}, status=500)
            return

        if raw_path == "/api/restore-layout":
            try:
                self._send_json(restore_single_screen())
            except Exception as exc:
                self._send_json({"error": f"恢复单屏失败: {exc}"}, status=500)
            return

        if raw_path == "/api/open-ppt":
            day_num = body.get("day")
            bank = load_bank()
            day_obj = next((d for d in bank.get("days", []) if d["day"] == day_num), None)
            if not day_obj:
                self._send_json({"error": f"未找到第 {day_num} 天课程"}, status=404)
                return
            ppt_path = PPT_SOURCE_DIR / day_obj.get("ppt_file", "")
            if not ppt_path.exists():
                self._send_json({"error": f"PPT 文件不存在: {ppt_path}"}, status=404)
                return
            try:
                if sys.platform == "win32":
                    os.startfile(str(ppt_path))
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", str(ppt_path)])
                else:
                    subprocess.Popen(["xdg-open", str(ppt_path)])
                self._send_json({"ok": True, "path": str(ppt_path)})
            except Exception as exc:
                self._send_json({"error": f"无法打开 PPT: {exc}"}, status=500)
            return

        if raw_path == "/api/run":
            pid = body.get("problem_id")
            code = body.get("code", "")
            mode = body.get("mode", "submit")
            bank = load_bank()
            problem = next((p for p in bank.get("problems", []) if p["id"] == pid), None)
            if not problem:
                self._send_json({"error": f"未找到题目 {pid}"}, status=404)
                return

            res = judge_sql(bank, problem, code, mode=mode) if problem["type"] == "sql" else judge_python(problem, code)
            progress = load_progress()
            progress.setdefault("drafts", {})[pid] = code
            if mode == "submit" and res.get("status") == "accepted":
                solved = set(progress.get("solved", []))
                solved.add(pid)
                progress["solved"] = sorted(solved)
            save_progress(progress)
            res["solved"] = progress.get("solved", [])
            self._send_json(res)
            return

        if raw_path == "/api/save":
            pid = body.get("problem_id")
            code = body.get("code", "")
            if pid:
                progress = load_progress()
                progress.setdefault("drafts", {})[pid] = code
                save_progress(progress)
            self._send_json({"ok": True})
            return

        if raw_path == "/api/problems":
            new_p = body.get("problem")
            if not isinstance(new_p, dict):
                self._send_json({"error": "缺少 problem 对象"}, status=400)
                return
            required = ["id", "type", "title", "description", "solution"]
            missing = [k for k in required if not new_p.get(k)]
            if missing:
                self._send_json({"error": f"缺少必填字段: {missing}"}, status=400)
                return
            new_p.setdefault("day", 1)
            bank = load_bank()
            existing = {p["id"] for p in bank.get("problems", [])}
            if new_p["id"] in existing:
                bank["problems"] = [new_p if p["id"] == new_p["id"] else p for p in bank["problems"]]
            else:
                bank.setdefault("problems", []).append(new_p)
            save_bank(bank)
            self._send_json({"ok": True, "count": len(bank["problems"])})
            return

        self._send_json({"error": "Not Found"}, status=404)


class ExclusiveThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = False

    def server_bind(self) -> None:
        if os.name == "nt" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            try:
                self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            except OSError:
                pass
        super().server_bind()


def main() -> None:
    parser = argparse.ArgumentParser(description="LocalCode 3.1 沉浸式学习舱")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=18765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    url = f"http://{args.host}:{args.port}"
    server = ExclusiveThreadingHTTPServer((args.host, args.port), TrainerHandler)
    print(f"[LocalCode] Running at {url}", flush=True)
    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
