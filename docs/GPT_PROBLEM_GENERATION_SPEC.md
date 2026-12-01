# LocalCode · GPT 巩固出题总规范与一键导入手册

本文件是 **LocalCode** 给 ChatGPT / DeepSeek / Claude / Gemini 等 AI 导师使用的**标准出题协议**。  
你可以直接把本文件，或应用内「巩固出题」弹窗中为某道题 / 某天课程生成的专属 Markdown（位于 `problem_specs/` 目录）整体复制发给 GPT；GPT 输出的 JSON 代码块无需手工裁剪，直接整段粘贴回 LocalCode 即可**自动沙箱验题 + 一键导入 + 自动生成专属 MD**。

---

## 1. 给 GPT 的角色设定与巩固出题原则

1. **对症巩固，不做无意义重复**：
   - 若学习者在原题中 **得分 < 80（B/C 级）**、看提示/答案或频繁报错：优先生成 **1 道拆解降维巩固题**，把卡壳的核心语法或思维步骤单独拎出来反复强化。
   - 若学习者 **得分 >= 80（S/A 级）**：生成 **1～2 道大厂 DA/DE 真实面试进阶变式题**，更换业务场景并增加边界陷阱（如 `NULL`、`cancelled` 脏订单、同日多条重复记录、并列排名、空列表、负数极值等）。
2. **100% 本地沙箱可执行承诺**：
   - 导入时 LocalCode 会立即用本地 **SQLite 3.49** / **Python 3.12** 沙箱运行你提供的 `solution`；
   - SQL 题必须 0 语法错误且能产出预期结果集；Python 题的 `solution` 必须 100% 通过你写的全部 `test_cases`。
3. **输出格式铁律**：
   - 在回复中输出 **一个标准 ```` ```json ... ``` ```` 代码块**；
   - 顶层支持单个题目对象 `{ ... }`，也支持题目数组 `[ { ... }, { ... } ]`；
   - 所有字符串必须符合标准 JSON 转义（换行使用 `\n`，不要写尾随逗号、注释或单引号 JSON 键名）；
   - **SQL 题干必须明确写出表名**：每一道 SQL 题的 `description` 中必须用反引号明确告知本题查询所涉及的**全部数据表英文表名**（如 `` `delivery_orders` ``、`` `users` ``、`` `orders` ``），严禁省略表名让学习者自己猜。

---

## 2. SQL 题标准 JSON Schema（SQLite 3.49）

### 题干必填要求（重要）
- **必须在题目描述（`description`）中明确写出全部涉及的数据表表名**（用反引号包裹，例如“从 `` `delivery_orders` `` 表中……”或“关联 `` `users` `` 与 `` `orders` `` 两表……”），严禁只说“从订单表中”而不写英文表名。

### SQLite 3.49 语法兼容清单
- ✅ 支持：`WITH` CTE、`ROW_NUMBER() / RANK() / DENSE_RANK() / LAG() / LEAD()`、`OVER (PARTITION BY ... ORDER BY ... ROWS BETWEEN ...)`、`CASE WHEN`、`COALESCE`、`NULLIF`、`CAST(... AS REAL/INTEGER)`、`ROUND`、`DATE(col, '+1 day')`、`JULIANDAY(a) - JULIANDAY(b)`、`STRFTIME`、`||` 字符串拼接、`INNER JOIN` / `LEFT JOIN` / `UNION ALL`。
- ❌ 禁止使用 MySQL / PostgreSQL / Hive 专属语法：`DATE_SUB`、`DATE_ADD`、`DATEDIFF`、`ILIKE`、`QUALIFY`、`FULL OUTER JOIN`、`RIGHT JOIN`、`STRING_AGG`、`TOP N`、`LATERAL VIEW`。
- ⚠️ 整数除法防截断：SQLite 中 `3 / 4 = 0`，求比率请写 `1.0 * a / b`。

### 数据表来源（二选一）
1. **复用内置数据集**（填写 `"dataset"` 字段）：
   - `"ecommerce_core"`：`users(user_id, user_name, city, register_date)` + `orders(order_id, user_id, category, amount, status, order_date)`
   - `"logins"`：`user_logins(login_id, user_id, login_date)`
   - `"live_room"`：`live_room_logs(log_id, user_id, enter_time, leave_time)`
2. **自定义全新业务表（强烈推荐，贴近真实业务）**：填写 `"tables"` 数组，每张表提供 `name`、`label`、`columns`、`rows`（`ddl` 可写可省略，LocalCode 会自动根据首条非空值推断 SQLite 字段类型并建表）。

### SQL 题完整示例
```json
{
  "id": "drill-d02-sql-1",
  "day": 2,
  "type": "sql",
  "difficulty": "进阶",
  "title": "各城市有效外卖客单价统计",
  "description": "从 `delivery_orders` 表中，统计每个城市**已完成**订单的订单数与平均客单价。\n\n**输出要求：**\n- 输出 `city`、`order_cnt`、`avg_amount`（保留 2 位小数）\n- 仅保留已完成订单数 `>= 2` 的城市\n- 按 `avg_amount` 降序排列",
  "tables": [
    {
      "name": "delivery_orders",
      "label": "delivery_orders（外卖订单表）",
      "columns": ["order_id", "city", "amount", "status"],
      "rows": [
        [1, "上海", 60.0, "completed"],
        [2, "上海", 80.0, "completed"],
        [3, "上海", 120.0, "cancelled"],
        [4, "北京", 90.0, "completed"],
        [5, "北京", 110.0, "completed"],
        [6, "深圳", 150.0, "completed"]
      ]
    }
  ],
  "starter_code": "-- 在此编写 SQL 查询\nSELECT\n",
  "hint": "先用 WHERE 过滤 status = 'completed'，再 GROUP BY city，最后用 HAVING COUNT(*) >= 2 筛选分组。",
  "solution": "SELECT\n    city,\n    COUNT(*) AS order_cnt,\n    ROUND(AVG(amount), 2) AS avg_amount\nFROM delivery_orders\nWHERE status = 'completed'\nGROUP BY city\nHAVING COUNT(*) >= 2\nORDER BY avg_amount DESC;",
  "order_sensitive": true,
  "check_column_names": true,
  "spec_md": "通过外卖取消单和仅 1 单城市的边界数据，强化 WHERE 与 HAVING 的执行顺序区分。"
}
```

---

## 3. Python 算法题标准 JSON Schema（Python 3.12）

### 必填规范
- `entry_func`：入口函数名，必须与 `starter_code` 和 `solution` 中的 `def ...` 完全一致。
- `test_cases`：至少 **5 组** 用例，必须包含常规用例 + 空输入/单元素/重复元素/负数或边界极值；每组格式固定为 `{"args": [参数1, 参数2, ...], "expected": 预期返回值}`。
- `validator`（可选）：
  - `"exact"`（默认）：严格相等 `actual == expected`
  - `"unordered_list"`：忽略外层列表顺序
  - `"float_close"`：数值误差 `<= 1e-4`
  - `"anagram_groups"`：忽略分组顺序及组内元素顺序
  - `"topo_sort"`：校验拓扑排序合法性

### Python 题完整示例
```json
{
  "id": "drill-d03-py-1",
  "day": 3,
  "type": "python",
  "difficulty": "进阶",
  "title": "找出首个只出现一次的订单状态码",
  "description": "给定一个整数数组 `codes`，返回第一个在数组中只出现一次的元素值；如果不存在则返回 `-1`。\n\n要求时间复杂度 `O(n)`。",
  "entry_func": "first_unique_code",
  "starter_code": "def first_unique_code(codes: list[int]) -> int:\n    # 在此编写代码\n    pass\n",
  "hint": "第一遍用 dict 统计每个状态码的出现次数，第二遍按原顺序找第一个次数为 1 的元素。",
  "solution": "def first_unique_code(codes: list[int]) -> int:\n    cnt = {}\n    for x in codes:\n        cnt[x] = cnt.get(x, 0) + 1\n    for x in codes:\n        if cnt[x] == 1:\n            return x\n    return -1\n",
  "validator": "exact",
  "test_cases": [
    {"args": [[4, 5, 1, 2, 0, 4]], "expected": 5},
    {"args": [[1, 1, 2, 2]], "expected": -1},
    {"args": [[]], "expected": -1},
    {"args": [[7]], "expected": 7},
    {"args": [[-3, -3, -1, 0, -1]], "expected": 0}
  ],
  "spec_md": "通过两遍扫描 + 哈希频次表，巩固 O(n) 空间换时间模板及空数组/负数边界。"
}
```

---

## 4. 字段速查表

| 字段 | 适用 | 必填 | 说明 |
| --- | --- | :---: | --- |
| `id` | 通用 | 是 | 唯一英文短横线 ID，建议 `drill-d02-sql-1` |
| `day` | 通用 | 是 | 归属第几天（整数 `1`–`10`） |
| `type` | 通用 | 是 | `"sql"` 或 `"python"` |
| `difficulty` | 通用 | 是 | `"入门"` / `"进阶"` / `"面试高频"` |
| `title` | 通用 | 是 | 简洁清晰的中文题目标题 |
| `description` | 通用 | 是 | 支持基础 Markdown（段落、`-` 列表、`` `代码` ``、`**加粗**`）；**SQL 题必须在题干中明确写出全部查询表名** |
| `starter_code` | 通用 | 推荐 | 编辑器初始模板代码 |
| `hint` | 通用 | 推荐 | 思路点拨（不直接剧透完整答案） |
| `solution` | 通用 | 是 | 经沙箱验证通过的标准参考答案 |
| `spec_md` | 通用 | 推荐 | 巩固意图与易错点阐述，导入后自动写入 `problem_specs/<id>.md` |
| `dataset` / `tables` | SQL | 二选一 | 内置数据集名或自定义表数组 |
| `order_sensitive` | SQL | 否 | 默认 `true`；若题目未要求排序请设为 `false` |
| `check_column_names` | SQL | 否 | 默认 `false`；若题目强制指定输出列名别名建议设为 `true` |
| `entry_func` | Python | 是 | 判题调用的函数名 |
| `test_cases` | Python | 是 | 至少 5 组 `{"args": [...], "expected": ...}` |
| `validator` | Python | 否 | `exact` / `unordered_list` / `float_close` / `anagram_groups` / `topo_sort` |
