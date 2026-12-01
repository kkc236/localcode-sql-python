"""LocalCode 3.0：本地零依赖 10 天 SQL + Python 沉浸式学习与判题服务。"""

from __future__ import annotations

import argparse
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from ai_dock import AI_PROVIDERS, open_ai_split_dock, restore_single_screen

DATA_DIR = (
    Path(os.environ["LOCALCODE_DATA_DIR"]).expanduser().resolve()
    if os.environ.get("LOCALCODE_DATA_DIR")
    else BASE_DIR
)
BUNDLE_PROBLEMS_FILE = BASE_DIR / "problems.json"
BUNDLE_SPECS_DIR = BASE_DIR / "problem_specs"
PROBLEMS_FILE = DATA_DIR / "problems.json"
PROGRESS_FILE = DATA_DIR / "progress.json"
INDEX_FILE = BASE_DIR / "index.html"
SLIDES_CACHE_DIR = BASE_DIR / "slides_cache"
PROBLEM_SPECS_DIR = DATA_DIR / "problem_specs"
DOCS_DIR = BASE_DIR / "docs"
PPT_SOURCE_DIR = (
    BASE_DIR / "slides"
    if (BASE_DIR / "slides").exists()
    else BASE_DIR.parent / "sql-python-tutorial" / "slides"
)


def init_data_dir() -> None:
    """当应用运行于只读目录（如 macOS /Applications/LocalCode.app）时，将可写题库与进度隔离到 DATA_DIR，并保留用户巩固题。"""
    if DATA_DIR == BASE_DIR:
        return
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROBLEM_SPECS_DIR.mkdir(parents=True, exist_ok=True)

    if not PROBLEMS_FILE.exists():
        shutil.copy2(BUNDLE_PROBLEMS_FILE, PROBLEMS_FILE)
    else:
        # 升级应用时同步最新内置题库与课程元数据，同时完整保留用户的 custom 巩固题
        try:
            bundled = json.loads(BUNDLE_PROBLEMS_FILE.read_text(encoding="utf-8"))
            existing = json.loads(PROBLEMS_FILE.read_text(encoding="utf-8"))
            custom_probs = [p for p in existing.get("problems", []) if p.get("custom")]
            merged = dict(bundled)
            merged["problems"] = list(bundled.get("problems", [])) + custom_probs
            PROBLEMS_FILE.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass

    if BUNDLE_SPECS_DIR.exists():
        for src in BUNDLE_SPECS_DIR.glob("*.md"):
            dst = PROBLEM_SPECS_DIR / src.name
            if not dst.exists():
                try:
                    shutil.copy2(src, dst)
                except OSError:
                    pass


init_data_dir()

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
    if validator == "float_close":
        try:
            return abs(float(actual) - float(expected)) <= 1e-4
        except Exception:
            return False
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


def default_progress() -> dict:
    return {
        "solved": [],
        "drafts": {},
        "block_drafts": {},
        "session": {
            "view": "overview",
            "current_day": 1,
            "current_pid": None,
            "ed_mode": "code",
            "slide_positions": {},
            "slides_viewed": {},
        },
        "stats": {},
        "focus": {
            "total_focus_sec": 0,
            "total_pomodoros": 0,
            "daily": {},
        },
    }


def load_progress() -> dict:
    with DATA_LOCK:
        base = default_progress()
        if not PROGRESS_FILE.exists():
            return base
        try:
            data = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return base
            data.setdefault("solved", [])
            data.setdefault("drafts", {})
            data.setdefault("block_drafts", {})
            sess = data.setdefault("session", {})
            for k, v in base["session"].items():
                sess.setdefault(k, v if not isinstance(v, dict) else dict(v))
            data.setdefault("stats", {})
            foc = data.setdefault("focus", {})
            foc.setdefault("total_focus_sec", 0)
            foc.setdefault("total_pomodoros", 0)
            foc.setdefault("daily", {})
            return data
        except Exception:
            return base


def save_progress(progress: dict) -> None:
    with DATA_LOCK:
        PROGRESS_FILE.write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")


def infer_sqlite_ddl(tbl: dict) -> str:
    if tbl.get("ddl"):
        return str(tbl["ddl"])
    name = re.sub(r"[^A-Za-z0-9_]", "_", str(tbl.get("name", "custom_tbl")))
    cols = tbl.get("columns", [])
    rows = tbl.get("rows", [])
    col_defs = []
    for idx, col in enumerate(cols):
        col_clean = re.sub(r"[^A-Za-z0-9_]", "_", str(col))
        sample = None
        for r in rows:
            if idx < len(r) and r[idx] is not None:
                sample = r[idx]
                break
        if isinstance(sample, bool) or isinstance(sample, int):
            ctype = "INTEGER"
        elif isinstance(sample, float):
            ctype = "REAL"
        else:
            ctype = "TEXT"
        col_defs.append(f'"{col_clean}" {ctype}')
    return f'CREATE TABLE "{name}" ({", ".join(col_defs)});'


def resolve_tables(bank: dict, problem: dict) -> list[dict]:
    if "tables" in problem and problem["tables"]:
        out = []
        for t in problem["tables"]:
            item = dict(t)
            item["ddl"] = infer_sqlite_ddl(item)
            out.append(item)
        return out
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
        ddl = infer_sqlite_ddl(tbl)
        cur.executescript(ddl)
        cols = tbl["columns"]
        placeholders = ", ".join(["?"] * len(cols))
        col_list = ", ".join(f'"{c}"' for c in cols)
        cur.executemany(
            f'INSERT INTO "{tbl["name"]}" ({col_list}) VALUES ({placeholders})',
            tbl["rows"],
        )
    conn.commit()
    return conn


def get_target_seconds(problem: dict) -> int:
    diff = str(problem.get("difficulty", "进阶"))
    if "入门" in diff or "简单" in diff:
        return 300   # 5 min
    if "高频" in diff or "困难" in diff or "综合" in diff:
        return 900   # 15 min
    return 600       # 10 min


def default_problem_stat() -> dict:
    return {
        "attempts": 0,
        "failed_attempts": 0,
        "runs": 0,
        "time_spent_sec": 0,
        "used_hint": False,
        "used_blocks": False,
        "viewed_solution": False,
        "applied_solution": False,
        "best_score": None,
        "best_grade": None,
        "last_score": None,
        "last_grade": None,
        "last_breakdown": None,
        "last_solved_at": None,
    }


def score_to_grade(score: int) -> str:
    if score >= 90:
        return "S"
    if score >= 80:
        return "A"
    if score >= 65:
        return "B"
    return "C"


def compute_mastery_score(problem: dict, st: dict) -> dict:
    target_sec = get_target_seconds(problem)
    elapsed_sec = max(1, int(st.get("time_spent_sec") or 0))
    failed = max(0, int(st.get("failed_attempts") or 0))

    # 1. Correctness (40)
    correctness = 40

    # 2. First-try Accuracy (20): -3 per failed submit, floor 5
    accuracy = max(5, 20 - failed * 3)

    # 3. Interview Speed Efficiency (20)
    ratio = elapsed_sec / float(target_sec)
    if ratio <= 1.0:
        speed = 20
    elif ratio <= 1.5:
        speed = 16
    elif ratio <= 2.5:
        speed = 12
    else:
        speed = 8

    # 4. Independence (20)
    indep = 20
    if st.get("used_hint"):
        indep -= 3
    if st.get("used_blocks"):
        indep -= 5
    if st.get("applied_solution"):
        indep -= 12
    elif st.get("viewed_solution"):
        indep -= 8
    independence = max(2, indep)

    total = max(0, min(100, correctness + accuracy + speed + independence))
    grade = score_to_grade(total)
    return {
        "score": total,
        "grade": grade,
        "breakdown": {
            "correctness": correctness,
            "accuracy": accuracy,
            "speed": speed,
            "independence": independence,
            "elapsed_sec": elapsed_sec,
            "target_sec": target_sec,
            "failed_attempts": failed,
        },
    }


def today_key() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def safe_spec_filename(pid: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_\-]", "_", str(pid))
    return f"{cleaned}.md"


def format_schema_md(tables: list[dict]) -> str:
    if not tables:
        return "（无数据表）"
    parts = []
    for t in tables:
        cols = ", ".join(f"`{c}`" for c in t.get("columns", []))
        tname = str(t.get("name", ""))
        tlabel = str(t.get("label") or tname)
        heading = f"### 表 {tlabel}" if tlabel.startswith(tname) else f"### 表 `{tname}`（{tlabel}）"
        parts.append(heading)
        parts.append(f"- 字段：{cols}")
        if t.get("ddl"):
            parts.append(f"- DDL：`{t['ddl']}`")
        rows = t.get("rows", [])[:5]
        if rows and t.get("columns"):
            header = "| " + " | ".join(str(c) for c in t["columns"]) + " |"
            sep = "| " + " | ".join(["---"] * len(t["columns"])) + " |"
            body = ["| " + " | ".join("NULL" if v is None else str(v) for v in r) + " |" for r in rows]
            parts.append("\n".join([header, sep] + body))
            if len(t.get("rows", [])) > 5:
                parts.append(f"（共 {len(t['rows'])} 行，上表展示前 5 行）")
        parts.append("")
    return "\n".join(parts).strip()


def infer_consolidation_angles(problem: dict, day_obj: dict | None) -> list[str]:
    ptype = problem.get("type", "sql")
    text = f"{problem.get('title', '')} {problem.get('description', '')} {problem.get('solution', '')}".lower()
    if ptype == "sql":
        angles = []
        if "row_number" in text or "over" in text or "partition by" in text:
            angles.append("窗口函数变式：保留分组 Top-N / 排名 / 滚动窗口结构，换一个新业务维度（如按城市/渠道/月份分组，或比较 `ROW_NUMBER` vs `DENSE_RANK` 并列处理）。")
        if "left join" in text or "inner join" in text:
            angles.append("多表连接防坑：重点强化 `LEFT JOIN` 中把右表过滤条件写在 `ON` 还是 `WHERE` 的区别，以及 `COALESCE(..., 0)` 或反查 `IS NULL`。")
        if "case when" in text or "having" in text or "group by" in text:
            angles.append("分组聚合与条件统计：设计带脏数据（如 `cancelled` / `refunded` / `NULL`）的业务表，强化 `WHERE` 前置过滤与 `HAVING` 组后筛选或 `CASE WHEN` 行转列。")
        if "lag" in text or "lead" in text or "julianday" in text or "login_date" in text:
            angles.append("时间序列与留存/连登：设计日期间隔、复购周期、次日/7日留存或连续达标天数的变式场景，考察去重与边界日期处理。")
        if not angles:
            angles.append("同考点业务迁移：保持核心 SQL 语法结构一致，换一个新的业务数据集或增加 1 个容易踩坑的边界条件（如排序空值、并列第二、过滤取消单）。")
        angles.append("题干必须写明表名（硬性要求）：在 `description` 题目描述中，必须用反引号明确告知本题需要查询的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。")
        angles.append("拆解与进阶二选一：若学习者本题得分 < 80 或有报错，优先出 1 道「拆解降维巩固题」；若已 S/A 级通过，出 1 道「大厂面试加压变式题」。")
        return angles
    else:
        return [
            "同算法模板迁移：保留核心数据结构/算法思想（如哈希表、双指针、滑窗、栈、堆、贪心、DFS、DP），替换成贴近数据分析/工程的新业务外壳。",
            "边界条件加压：在 `test_cases` 中必须覆盖空输入、单元素、重复元素、全负数/极值等面试高频边界用例（至少 5 组测试用例）。",
            "复杂度要求明确：在题干中写清期望时间复杂度与空间复杂度（例如要求 O(n) 而非 O(n^2) 暴力解法）。",
            "若顺带生成 SQL 巩固题，必须在 `description` 题干中用反引号明确写出全部涉及的数据表英文表名（严禁省略表名）。",
        ]


def render_problem_spec_md(bank: dict, problem: dict) -> str:
    day_num = int(problem.get("day") or 1)
    day_obj = next((d for d in bank.get("days", []) if d["day"] == day_num), None)
    day_title = day_obj["title"] if day_obj else f"Day {day_num}"
    ptype = problem.get("type", "sql")
    tables = resolve_tables(bank, problem) if ptype == "sql" else []
    angles = infer_consolidation_angles(problem, day_obj)

    lines = [
        f"# 题目专属阐述 · {problem.get('title', problem['id'])}",
        "",
        "## 1. 题目档案",
        f"- **题目 ID**：`{problem['id']}`",
        f"- **所属课程**：Day {day_num:02d} · {day_title}",
        f"- **题型**：`{ptype.upper()}`（{'SQLite 3.49' if ptype == 'sql' else 'Python 3.12'}）",
        f"- **难度等级**：{problem.get('difficulty', '进阶')}（参考面试基准时长：{get_target_seconds(problem) // 60} 分钟）",
    ]
    if ptype == "sql":
        lines.append(f"- **内置数据集**：`{problem.get('dataset') or 'custom_tables（题目自带自定义表）'}`")
        lines.append(f"- **判题规则**：顺序敏感=`{bool(problem.get('order_sensitive', True))}`，严格校验列名=`{bool(problem.get('check_column_names', False))}`")
    else:
        lines.append(f"- **入口函数名**：`{problem.get('entry_func', 'solve')}`")
        lines.append(f"- **判题校验器**：`{problem.get('validator', 'exact')}`")

    lines += [
        "",
        "## 2. 题目描述与业务目标",
        problem.get("description", "").strip(),
        "",
        "## 3. 核心思路与易错提醒",
        problem.get("hint") or "先明确输入与输出粒度，再分步构建查询或算法逻辑。",
    ]

    if problem.get("spec_md"):
        lines += ["", "## 3.5 补充阐述", str(problem["spec_md"]).strip()]

    if ptype == "sql":
        lines += [
            "",
            "## 4. 数据表结构与样例数据",
            format_schema_md(tables),
            "",
            "## 5. 标准参考实现（SQLite 3.49）",
            "```sql",
            (problem.get("solution") or "").strip(),
            "```",
        ]
    else:
        tc_preview = json.dumps(problem.get("test_cases", [])[:4], ensure_ascii=False, indent=2)
        lines += [
            "",
            "## 4. 函数签名与代表性测试用例",
            "```python",
            (problem.get("starter_code") or "").strip(),
            "```",
            "```json",
            tc_preview,
            "```",
            "",
            "## 5. 标准参考实现（Python 3.12）",
            "```python",
            (problem.get("solution") or "").strip(),
            "```",
        ]

    lines += [
        "",
        "## 6. 建议 GPT 生成的巩固变式方向",
        *[f"- {a}" for a in angles],
        "",
    ]
    return "\n".join(lines)


def render_day_spec_md(bank: dict, day_num: int) -> str:
    day_obj = next((d for d in bank.get("days", []) if d["day"] == day_num), None)
    if not day_obj:
        return f"# Day {day_num:02d} 课程专属阐述\n"
    day_probs = [p for p in bank.get("problems", []) if int(p.get("day") or 1) == day_num]
    lines = [
        f"# Day {day_num:02d} 课程专属阐述 · {day_obj['title']}",
        "",
        "## 1. 本课核心主题",
        f"- **副标题**：{day_obj.get('subtitle', '')}",
        f"- **课程目标**：{day_obj.get('summary', '')}",
        f"- **关联课件**：`slides/{day_obj.get('ppt_file', '')}`",
        "",
        f"## 2. 本课现有练习题清单（共 {len(day_probs)} 题）",
    ]
    for idx, p in enumerate(day_probs, start=1):
        lines.append(f"### {idx}. `{p['id']}` · {p['title']}（{p['type'].upper()} / {p.get('difficulty', '进阶')}）")
        lines.append(f"- 考察要点：{p.get('hint') or p.get('description', '').splitlines()[0]}")
        if p["type"] == "sql":
            lines.append(f"- 数据集：`{p.get('dataset') or 'custom_tables'}`")
        else:
            lines.append(f"- 入口函数：`{p.get('entry_func')}`")
        lines.append("")

    lines += [
        "## 3. 本课可用内置 SQL 数据集（可直接复用，也可自建 `tables`）",
        "- `ecommerce_core`：`users(user_id, user_name, city, register_date)` + `orders(order_id, user_id, category, amount, status, order_date)`（含 `cancelled` 脏订单）",
        "- `logins`：`user_logins(login_id, user_id, login_date)`（含同日重复登录）",
        "- `live_room`：`live_room_logs(log_id, user_id, enter_time, leave_time)`",
        "",
        "## 4. 整课巩固出题建议",
        f"- 请围绕 **Day {day_num:02d}「{day_obj['title']}」** 的核心知识点，设计 **2 道** 互补的巩固题（例如 1 道 SQL 业务变式 + 1 道 Python 算法巩固，或针对学习者薄弱题型连续出 2 道由浅入深的巩固题）。",
        "- 避免照抄原题，请更换业务场景或加入 1～2 个真实大厂 DA/DE 面试高频边界陷阱。",
        "- **题干必须写明表名（硬性要求）**：所有 SQL 题的 `description` 题目描述中，必须用反引号明确告知本题查询所涉及的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。",
        "",
    ]
    return "\n".join(lines)


def ensure_problem_spec_file(bank: dict, problem: dict, overwrite: bool = False) -> Path:
    PROBLEM_SPECS_DIR.mkdir(parents=True, exist_ok=True)
    path = PROBLEM_SPECS_DIR / safe_spec_filename(problem["id"])
    if overwrite or not path.exists():
        path.write_text(render_problem_spec_md(bank, problem), encoding="utf-8")
    return path


def ensure_day_spec_file(bank: dict, day_num: int, overwrite: bool = False) -> Path:
    PROBLEM_SPECS_DIR.mkdir(parents=True, exist_ok=True)
    path = PROBLEM_SPECS_DIR / f"day{int(day_num):02d}.md"
    if overwrite or not path.exists():
        path.write_text(render_day_spec_md(bank, day_num), encoding="utf-8")
    return path


def build_gpt_json_contract(target_day: int, preferred_type: str = "sql") -> str:
    return f"""---

## 给 GPT 的严格出题指令与 LocalCode 一键导入规范

请你扮演我的 **大厂数据分析（DA）/ 数据工程（DE）实战面试教练**。请先仔细阅读上面的题目/课程阐述与我当前的作答记录，然后为我量身定制 **1～2 道针对性巩固题**，并严格按下方 JSON 规范输出，以便我**直接复制你的回复粘贴到 LocalCode 一键导入并自动判题**。

### 出题策略要求
1. **对症下药**：如果我在原题得分偏低（< 80 分）、用了提示/答案或出现报错，优先出 1 道「拆解难点、强化薄弱环节」的巩固题；如果我已经 S/A 级高分通过，请出 1 道「大厂真实面试进阶变式题」。
2. **禁止照抄原题**：请构造新的业务背景或新的边界陷阱（如 `NULL`、`cancelled` 脏数据、并列排名、跨天/同日去重、空数组、负数极值等）。
3. **100% 可执行自检**：你必须先在脑中完整推演一遍 SQL / Python 代码在 **SQLite 3.49** / **Python 3.12** 下的执行结果，确保参考答案零报错、所有测试用例预期值精确无误！

### 严格输出格式要求
- 请在回复最后（或仅）输出 **一个**标准 ```json ... ``` 代码块。
- 顶层可以是**单个题目对象 `{{ ... }}`**，或**题目数组 `[ {{ ... }}, {{ ... }} ]`**。
- `id` 必须唯一且仅使用英文、数字、短横线（建议格式：`drill-d{target_day:02d}-{preferred_type}-1`）。
- `day` 填 `{target_day}`（1～10 之间的整数）。
- `difficulty` 只能从 `"入门"` / `"进阶"` / `"面试高频"` 中三选一。
- **可附带 `"spec_md"` 字段**：用简短 Markdown 写明「这道巩固题考什么、为什么出这题、核心易错点」，导入时 LocalCode 会自动为该题生成专属 `.md` 阐述文件！

### A. SQL 题标准 JSON Schema（必须兼容 SQLite 3.49）
- **题干必须写明表名（硬性要求）**：`description` 中必须用反引号明确写出本题查询需要用到的**全部数据表英文表名**（例如“从 `app_orders` 表中统计……”或“关联 `users` 与 `orders` 表……”），绝不能省略表名让学习者自己猜！
- **SQLite 兼容铁律**：禁止使用 MySQL/PG 专属语法（如 `DATE_SUB`、`DATEDIFF`、`ILIKE`、`QUALIFY`、`FULL OUTER JOIN`、`STRING_AGG`）；日期差请用 `JULIANDAY(a) - JULIANDAY(b)`，日期偏移请用 `DATE(col, '+1 day')`，除法防整数截断请乘 `1.0 *`。
- 数据来源二选一：
  - 复用内置数据集：`"dataset": "ecommerce_core"` 或 `"logins"` 或 `"live_room"`；
  - **推荐自由定制新业务表**：写 `"tables": [{{ "name": "表名", "label": "表名（中文说明）", "columns": ["col1", "col2"], "rows": [[...], [...]] }}]`（`ddl` 可写可省略，系统会自动推断建表；每张表给 6～12 行精心设计的含边界/脏数据的样例）。
```json
{{
  "id": "drill-d{target_day:02d}-sql-1",
  "day": {target_day},
  "type": "sql",
  "difficulty": "进阶",
  "title": "巩固题标题（简洁业务名）",
  "description": "从 `app_orders` 表中，统计各城市已完成订单的总销售额。\\n\\n**输出要求：**\\n- 列出需要输出的列名与含义\\n- 列出过滤与排序规则",
  "tables": [
    {{
      "name": "app_orders",
      "label": "app_orders（外卖订单表）",
      "columns": ["order_id", "city", "amount", "status"],
      "rows": [
        [1, "上海", 68.5, "completed"],
        [2, "上海", 42.0, "cancelled"],
        [3, "北京", 95.0, "completed"]
      ]
    }}
  ],
  "starter_code": "-- 在此编写 SQL 查询\\nSELECT\\n",
  "hint": "点拨核心思路与最容易踩的坑（不要直接泄露完整 SQL）。",
  "solution": "SELECT\\n    city,\\n    SUM(amount) AS total_sales\\nFROM app_orders\\nWHERE status = 'completed'\\nGROUP BY city\\nORDER BY total_sales DESC;",
  "order_sensitive": true,
  "check_column_names": true,
  "spec_md": "本题通过外卖取消单场景，巩固 WHERE 过滤与 GROUP BY 聚合的执行顺序。"
}}
```

### B. Python 算法题标准 JSON Schema（Python 3.12）
- 必须提供 `entry_func`、`starter_code`、`solution` 和至少 **5 组** 覆盖边界的 `test_cases`。
- `validator` 可选：`"exact"`（默认严格相等）、`"unordered_list"`（忽略列表顺序）、`"float_close"`（浮点误差 <= 1e-4）、`"anagram_groups"`、`"topo_sort"`。
- 每组用例格式：`{{"args": [参数1, 参数2, ...], "expected": 预期返回值}}`（注意 `args` 永远是参数数组）。
```json
{{
  "id": "drill-d{target_day:02d}-py-1",
  "day": {target_day},
  "type": "python",
  "difficulty": "进阶",
  "title": "巩固题标题",
  "description": "清晰描述输入、输出、数据范围与复杂度要求。",
  "entry_func": "solve_problem",
  "starter_code": "def solve_problem(nums: list[int]) -> int:\\n    # 在此编写代码\\n    pass\\n",
  "hint": "提示核心数据结构/算法思路与复杂度。",
  "solution": "def solve_problem(nums: list[int]) -> int:\\n    return sum(nums)\\n",
  "validator": "exact",
  "test_cases": [
    {{"args": [[1, 2, 3]], "expected": 6}},
    {{"args": [[]], "expected": 0}},
    {{"args": [[-5, 5]], "expected": 0}},
    {{"args": [[10]], "expected": 10}},
    {{"args": [[100, -20, 30]], "expected": 110}}
  ],
  "spec_md": "本题用于巩固对应算法模板及空列表/负数边界处理。"
}}
```
"""


def build_gpt_bundle(bank: dict, progress: dict, scope: str, target_id: str | None, day_num: int, last_error: str = "") -> dict:
    stats_map = progress.get("stats", {})
    drafts_map = progress.get("drafts", {})
    solved_set = set(progress.get("solved", []))

    if scope == "day":
        spec_path = ensure_day_spec_file(bank, day_num, overwrite=False)
        raw_md = spec_path.read_text(encoding="utf-8")
        day_probs = [p for p in bank.get("problems", []) if int(p.get("day") or 1) == day_num]
        perf_lines = ["## 我当前在 Day {:02d} 的掌握情况（供你精准出巩固题）".format(day_num)]
        for p in day_probs:
            pid = p["id"]
            st = stats_map.get(pid)
            status_txt = "已通过" if pid in solved_set else "未通过"
            if st and st.get("best_score") is not None:
                status_txt += f"（最高 {st['best_score']} 分 / {st['best_grade']} 级，错误提交 {st.get('failed_attempts', 0)} 次，耗时 {st.get('time_spent_sec', 0)} 秒）"
            perf_lines.append(f"- `{pid}` {p['title']}：{status_txt}")
        perf_block = "\n".join(perf_lines)
        contract = build_gpt_json_contract(day_num, "sql")
        title = f"Day {day_num:02d} 整课巩固 MD"
        return {
            "scope": "day",
            "title": title,
            "file_path": str(spec_path),
            "raw_md": raw_md,
            "gpt_bundle": f"{raw_md.strip()}\n\n{perf_block}\n\n{contract.strip()}\n",
        }

    problem = next((p for p in bank.get("problems", []) if p["id"] == target_id), None)
    if not problem:
        raise KeyError(f"未找到题目 {target_id}")
    spec_path = ensure_problem_spec_file(bank, problem, overwrite=False)
    raw_md = spec_path.read_text(encoding="utf-8")
    pid = problem["id"]
    st = stats_map.get(pid) or {}
    draft = (drafts_map.get(pid) or "").strip()
    perf_lines = [
        "## 我当前在本题的作答画像（请据此定制巩固题难度）",
        f"- **当前状态**：{'已通过' if pid in solved_set else '尚未通过'}",
    ]
    if st.get("best_score") is not None:
        perf_lines.append(
            f"- **评分与表现**：最高 `{st['best_score']} 分（{st['best_grade']} 级）`，最近 `{st.get('last_score')} 分`，累计耗时 `{st.get('time_spent_sec', 0)} 秒`，错误提交 `{st.get('failed_attempts', 0)} 次`"
        )
        flags = []
        if st.get("used_hint"):
            flags.append("看过提示")
        if st.get("used_blocks"):
            flags.append("用过积木辅助")
        if st.get("viewed_solution") or st.get("applied_solution"):
            flags.append("参考过标准答案")
        perf_lines.append(f"- **辅助使用**：{'、'.join(flags) if flags else '纯独立手写'}")
    if draft:
        lang = "sql" if problem["type"] == "sql" else "python"
        perf_lines += ["", "### 我最近写的代码", f"```{lang}", draft, "```"]
    if last_error:
        perf_lines += ["", f"### 最近一次报错/判题反馈\n{last_error}"]

    perf_block = "\n".join(perf_lines)
    contract = build_gpt_json_contract(int(problem.get("day") or 1), problem.get("type", "sql"))
    return {
        "scope": "problem",
        "id": pid,
        "title": f"{pid} · {problem['title']}",
        "file_path": str(spec_path),
        "raw_md": raw_md,
        "gpt_bundle": f"{raw_md.strip()}\n\n{perf_block}\n\n{contract.strip()}\n",
    }


def validate_and_normalize_problem(bank: dict, raw_p: dict) -> tuple[dict | None, str | None, str | None]:
    if not isinstance(raw_p, dict):
        return None, "题目必须是 JSON 对象。", None

    p = dict(raw_p)
    ptype = str(p.get("type", "")).strip().lower()
    if ptype not in ("sql", "python"):
        return None, f"字段 `type` 必须是 'sql' 或 'python'，当前为 {ptype!r}。", None
    p["type"] = ptype

    required = ["id", "title", "description", "solution"]
    missing = [k for k in required if not str(p.get(k) or "").strip()]
    if missing:
        return None, f"缺少必填字段：{missing}", None

    pid = re.sub(r"[^A-Za-z0-9_\-]", "-", str(p["id"]).strip())
    p["id"] = pid
    try:
        day_num = int(p.get("day") or 1)
    except Exception:
        day_num = 1
    p["day"] = max(1, min(10, day_num))
    p["difficulty"] = str(p.get("difficulty") or "进阶").strip()
    p["hint"] = str(p.get("hint") or "先拆解输入与输出口径，再分步实现并验证边界情况。").strip()
    p["custom"] = True

    if ptype == "sql":
        p.setdefault("starter_code", "-- 在此编写 SQL 查询\nSELECT\n")
        p["order_sensitive"] = bool(p.get("order_sensitive", True))
        p["check_column_names"] = bool(p.get("check_column_names", False))
        # Support either `tables` or `custom_tables` alias from GPT
        if not p.get("tables") and p.get("custom_tables"):
            p["tables"] = p.pop("custom_tables")
        tables = resolve_tables(bank, p)
        if not tables:
            return (
                None,
                f"SQL 题 `{pid}` 缺少有效数据表：请提供内置 `dataset`（ecommerce_core / logins / live_room）或自定义 `tables`。",
                f"你生成的 SQL 题 `{pid}` 缺少有效数据表，请补充 `dataset`（ecommerce_core/logins/live_room）或完整的 `tables`（含 name, columns, rows），重新输出完整 JSON。",
            )
        # Normalize inferred DDL onto custom tables so future reads are clean
        if p.get("tables"):
            norm_tbls = []
            for t in p["tables"]:
                if not isinstance(t, dict) or not t.get("name") or not t.get("columns") or not isinstance(t.get("rows"), list):
                    return None, f"SQL 题 `{pid}` 的自定义 `tables` 项缺少 name / columns / rows。", None
                item = dict(t)
                item.setdefault("label", item["name"])
                item["ddl"] = infer_sqlite_ddl(item)
                norm_tbls.append(item)
            p["tables"] = norm_tbls

        # 兜底确保题干中明确露出所有用到的表名，避免 GPT 漏写表名
        resolved_tbls = resolve_tables(bank, p)
        sol_lower = str(p.get("solution") or "").lower()
        used_names = [
            t["name"]
            for t in resolved_tbls
            if t.get("name") and (len(resolved_tbls) == 1 or re.search(rf"\b{re.escape(str(t['name']).lower())}\b", sol_lower))
        ]
        if not used_names:
            used_names = [t["name"] for t in resolved_tbls if t.get("name")]
        desc_text = str(p.get("description") or "").strip()
        missing_tbls = [name for name in used_names if not re.search(rf"\b{re.escape(name)}\b", desc_text, flags=re.IGNORECASE)]
        if missing_tbls:
            tbl_badges = "、".join(f"`{name}`" for name in used_names)
            p["description"] = f"**涉及数据表**：{tbl_badges}\n\n{desc_text}"

        # Sandbox verify solution executes cleanly in SQLite 3.49
        check = judge_sql(bank, p, p["solution"], mode="submit")
        if check.get("status") != "accepted":
            err = check.get("error") or check.get("diff_reason") or "参考 SQL 无法在 SQLite 3.49 下正常执行。"
            fix = (
                f"你刚才生成的 SQL 题 `{pid}` 在本地 SQLite 3.49 自检失败，报错如下：\n{err}\n\n"
                "请修正该题的 `tables` / `solution`（注意严格使用 SQLite 合法语法），重新输出完整可一键导入的 ```json 代码块。"
            )
            return None, f"SQL 题 `{pid}` 沙箱自检失败：{err}", fix
    else:
        if not p.get("entry_func"):
            m = re.search(r"def\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", str(p.get("solution", "")))
            if m:
                p["entry_func"] = m.group(1)
            else:
                return None, f"Python 题 `{pid}` 缺少 `entry_func` 函数名。", None
        tcs = p.get("test_cases")
        if not isinstance(tcs, list) or len(tcs) == 0:
            return None, f"Python 题 `{pid}` 缺少非空 `test_cases` 测试用例数组。", None
        for idx, tc in enumerate(tcs, start=1):
            if not isinstance(tc, dict) or "args" not in tc or "expected" not in tc or not isinstance(tc["args"], list):
                return None, f"Python 题 `{pid}` 第 {idx} 组测试用例格式错误，每组必须包含 `args`（数组）和 `expected`。", None
        if not p.get("starter_code"):
            p["starter_code"] = f"def {p['entry_func']}(*args):\n    # 在此编写代码\n    pass\n"
        p.setdefault("validator", "exact")

        # Sandbox verify solution passes 100% of its own test_cases
        check = judge_python(p, p["solution"])
        if check.get("status") != "accepted":
            err = check.get("error")
            if not err and check.get("results"):
                bad = next((r for r in check["results"] if not r.get("passed")), None)
                if bad:
                    err = f"用例 {bad['case']} 不通过：输入={bad['input']}，参考答案实际返回={bad['actual']}，但 expected 写了 {bad['expected']}"
            err = err or "参考答案未通过全部测试用例。"
            fix = (
                f"你刚才生成的 Python 题 `{pid}` 在本地 Python 3.12 沙箱自检失败：\n{err}\n\n"
                "请核对 `solution` 或修正对应 `test_cases` 中的 `expected`，重新输出完整可一键导入的 ```json 代码块。"
            )
            return None, f"Python 题 `{pid}` 沙箱自检失败：{err}", fix

    return p, None, None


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
                    "block_drafts": progress.get("block_drafts", {}),
                    "session": progress.get("session", {}),
                    "stats": progress.get("stats", {}),
                    "focus": progress.get("focus", {}),
                }
            )
            return

        if raw_path == "/api/spec-md":
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query)
            scope = (qs.get("scope", ["problem"])[0] or "problem").lower()
            pid = qs.get("id", [None])[0]
            day_num = int(qs.get("day", ["1"])[0] or 1)
            bank = load_bank()
            progress = load_progress()
            try:
                bundle = build_gpt_bundle(bank, progress, scope, pid, day_num)
                self._send_json(bundle)
            except KeyError as exc:
                self._send_json({"error": str(exc)}, status=404)
            except Exception as exc:
                self._send_json({"error": f"生成专属 MD 失败: {exc}"}, status=500)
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
            st = img_path.stat()
            etag = f'"{hashlib.md5(f"{img_path.name}:{st.st_size}:{int(st.st_mtime)}".encode()).hexdigest()}"'
            if self.headers.get("If-None-Match") == etag:
                self.send_response(HTTPStatus.NOT_MODIFIED)
                self.send_header("ETag", etag)
                self.send_header("Cache-Control", "public, max-age=86400")
                self.end_headers()
                return
            data = img_path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()
            self.wfile.write(data)
            return

        if raw_path == "/api/health":
            self._send_json({
                "ok": True,
                "app": "localcode",
                "version": "3.2.2",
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

        if raw_path == "/api/spec-md":
            scope = str(body.get("scope") or "problem").lower()
            pid = body.get("id")
            day_num = int(body.get("day") or 1)
            last_error = str(body.get("last_error") or "")
            bank = load_bank()
            progress = load_progress()
            try:
                bundle = build_gpt_bundle(bank, progress, scope, pid, day_num, last_error=last_error)
                self._send_json(bundle)
            except KeyError as exc:
                self._send_json({"error": str(exc)}, status=404)
            except Exception as exc:
                self._send_json({"error": f"生成专属 MD 失败: {exc}"}, status=500)
            return

        if raw_path == "/api/open-md":
            scope = str(body.get("scope") or "problem").lower()
            pid = body.get("id")
            day_num = int(body.get("day") or 1)
            bank = load_bank()
            try:
                if scope == "guide":
                    md_path = DOCS_DIR / "GPT_PROBLEM_GENERATION_SPEC.md"
                elif scope == "day":
                    md_path = ensure_day_spec_file(bank, day_num, overwrite=False)
                else:
                    problem = next((p for p in bank.get("problems", []) if p["id"] == pid), None)
                    if not problem:
                        self._send_json({"error": f"未找到题目 {pid}"}, status=404)
                        return
                    md_path = ensure_problem_spec_file(bank, problem, overwrite=False)
                if not md_path.exists():
                    self._send_json({"error": f"文件不存在: {md_path}"}, status=404)
                    return
                if sys.platform == "win32":
                    os.startfile(str(md_path))
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", str(md_path)])
                else:
                    subprocess.Popen(["xdg-open", str(md_path)])
                self._send_json({"ok": True, "path": str(md_path)})
            except Exception as exc:
                self._send_json({"error": f"无法打开 Markdown: {exc}"}, status=500)
            return

        if raw_path == "/api/session":
            progress = load_progress()
            sess = progress.setdefault("session", {})
            for key in ("view", "current_day", "current_pid", "ed_mode"):
                if key in body and body[key] is not None:
                    sess[key] = body[key]
            if isinstance(body.get("slide_positions"), dict):
                sp = sess.setdefault("slide_positions", {})
                for dk, val in body["slide_positions"].items():
                    sp[str(dk)] = max(0, int(val))
            if isinstance(body.get("slides_viewed"), dict):
                sv = sess.setdefault("slides_viewed", {})
                for dk, arr in body["slides_viewed"].items():
                    if isinstance(arr, list):
                        merged = sorted(set(sv.get(str(dk), [])) | {int(x) for x in arr if isinstance(x, int)})
                        sv[str(dk)] = merged
            save_progress(progress)
            self._send_json({"ok": True, "session": sess})
            return

        if raw_path == "/api/focus":
            progress = load_progress()
            foc = progress.setdefault("focus", {"total_focus_sec": 0, "total_pomodoros": 0, "daily": {}})
            day_k = today_key()
            daily = foc.setdefault("daily", {}).setdefault(day_k, {"focus_sec": 0, "pomodoros": 0, "solved_count": 0})

            delta_sec = max(0, min(600, int(body.get("delta_sec") or 0)))
            if delta_sec > 0:
                foc["total_focus_sec"] = int(foc.get("total_focus_sec") or 0) + delta_sec
                daily["focus_sec"] = int(daily.get("focus_sec") or 0) + delta_sec

            pomo_done = max(0, min(5, int(body.get("pomodoro_done") or 0)))
            if pomo_done > 0:
                foc["total_pomodoros"] = int(foc.get("total_pomodoros") or 0) + pomo_done
                daily["pomodoros"] = int(daily.get("pomodoros") or 0) + pomo_done

            pid = body.get("problem_id")
            if pid:
                st = progress.setdefault("stats", {}).setdefault(pid, default_problem_stat())
                p_delta = max(0, min(600, int(body.get("problem_delta_sec") or 0)))
                if p_delta > 0:
                    st["time_spent_sec"] = int(st.get("time_spent_sec") or 0) + p_delta
                ev = body.get("event")
                if ev == "hint":
                    st["used_hint"] = True
                elif ev == "blocks":
                    st["used_blocks"] = True
                elif ev == "view_solution":
                    st["viewed_solution"] = True
                elif ev == "apply_solution":
                    st["viewed_solution"] = True
                    st["applied_solution"] = True
                elif ev == "reset_attempt":
                    st["time_spent_sec"] = 0
                    st["failed_attempts"] = 0
                    st["used_hint"] = False
                    st["used_blocks"] = False
                    st["viewed_solution"] = False
                    st["applied_solution"] = False

            save_progress(progress)
            self._send_json({"ok": True, "focus": foc, "stats": progress.get("stats", {})})
            return

        if raw_path == "/api/run":
            pid = body.get("problem_id")
            code = body.get("code", "")
            mode = body.get("mode", "submit")
            elapsed_delta = max(0, min(3600, int(body.get("elapsed_delta_sec") or 0)))
            bank = load_bank()
            problem = next((p for p in bank.get("problems", []) if p["id"] == pid), None)
            if not problem:
                self._send_json({"error": f"未找到题目 {pid}"}, status=404)
                return

            res = judge_sql(bank, problem, code, mode=mode) if problem["type"] == "sql" else judge_python(problem, code)
            progress = load_progress()
            progress.setdefault("drafts", {})[pid] = code
            st = progress.setdefault("stats", {}).setdefault(pid, default_problem_stat())
            if elapsed_delta > 0:
                st["time_spent_sec"] = int(st.get("time_spent_sec") or 0) + elapsed_delta
            if mode == "run":
                st["runs"] = int(st.get("runs") or 0) + 1
            else:
                st["attempts"] = int(st.get("attempts") or 0) + 1
                if res.get("status") == "accepted":
                    solved = set(progress.get("solved", []))
                    first_ac = pid not in solved
                    solved.add(pid)
                    progress["solved"] = sorted(solved)

                    score_card = compute_mastery_score(problem, st)
                    st["last_score"] = score_card["score"]
                    st["last_grade"] = score_card["grade"]
                    st["last_breakdown"] = score_card["breakdown"]
                    st["last_solved_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    if st.get("best_score") is None or score_card["score"] >= int(st["best_score"]):
                        st["best_score"] = score_card["score"]
                        st["best_grade"] = score_card["grade"]
                    res["score_card"] = score_card

                    if first_ac:
                        foc = progress.setdefault("focus", {"total_focus_sec": 0, "total_pomodoros": 0, "daily": {}})
                        daily = foc.setdefault("daily", {}).setdefault(today_key(), {"focus_sec": 0, "pomodoros": 0, "solved_count": 0})
                        daily["solved_count"] = int(daily.get("solved_count") or 0) + 1
                else:
                    st["failed_attempts"] = int(st.get("failed_attempts") or 0) + 1

            save_progress(progress)
            res["solved"] = progress.get("solved", [])
            res["stats"] = progress.get("stats", {})
            res["focus"] = progress.get("focus", {})
            self._send_json(res)
            return

        if raw_path == "/api/save":
            pid = body.get("problem_id")
            code = body.get("code")
            block_draft = body.get("block_draft")
            if pid:
                progress = load_progress()
                if code is not None:
                    progress.setdefault("drafts", {})[pid] = code
                if isinstance(block_draft, list):
                    progress.setdefault("block_drafts", {})[pid] = block_draft
                save_progress(progress)
            self._send_json({"ok": True})
            return

        if raw_path == "/api/problems":
            raw_list = []
            if isinstance(body.get("problems"), list):
                raw_list = body["problems"]
            elif isinstance(body.get("problem"), dict):
                raw_list = [body["problem"]]
            else:
                self._send_json({"error": "缺少 problem 对象或 problems 数组"}, status=400)
                return

            if not raw_list:
                self._send_json({"error": "题目列表为空"}, status=400)
                return

            bank = load_bank()
            validated = []
            for raw_p in raw_list:
                norm, err, fix_prompt = validate_and_normalize_problem(bank, raw_p)
                if err:
                    self._send_json({"error": err, "fix_prompt": fix_prompt}, status=400)
                    return
                validated.append(norm)

            existing = {p["id"] for p in bank.get("problems", [])}
            imported_ids = []
            for new_p in validated:
                # 永远以“追加新题”方式导入，绝不覆盖任何内置原题或已有巩固题
                base_id = new_p["id"]
                cand_id = base_id
                if cand_id in existing:
                    if not cand_id.startswith("drill-"):
                        cand_id = f"drill-{base_id}"
                    stem = re.sub(r"-\d+$", "", cand_id)
                    seq = 2
                    while cand_id in existing:
                        cand_id = f"{stem}-{seq}"
                        seq += 1
                    new_p["id"] = cand_id
                bank.setdefault("problems", []).append(new_p)
                existing.add(new_p["id"])
                imported_ids.append(new_p["id"])

            save_bank(bank)
            for new_p in validated:
                ensure_problem_spec_file(bank, new_p, overwrite=True)
                ensure_day_spec_file(bank, int(new_p.get("day") or 1), overwrite=True)

            self._send_json({
                "ok": True,
                "count": len(bank["problems"]),
                "imported": imported_ids,
                "first_id": imported_ids[0],
            })
            return

        if raw_path == "/api/problems/delete":
            pid = str(body.get("problem_id") or "").strip()
            bank = load_bank()
            target = next((p for p in bank.get("problems", []) if p["id"] == pid), None)
            if not target:
                self._send_json({"error": f"未找到题目 {pid}"}, status=404)
                return
            if not target.get("custom"):
                self._send_json({"error": "内置课程题目受保护，仅支持删除自己导入的巩固题。"}, status=400)
                return
            day_num = int(target.get("day") or 1)
            bank["problems"] = [p for p in bank["problems"] if p["id"] != pid]
            save_bank(bank)
            spec_file = PROBLEM_SPECS_DIR / safe_spec_filename(pid)
            if spec_file.exists():
                try:
                    spec_file.unlink()
                except OSError:
                    pass
            ensure_day_spec_file(bank, day_num, overwrite=True)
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
