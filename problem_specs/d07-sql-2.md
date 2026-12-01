# 题目专属阐述 · 计算每日新用户的次日留存率

## 1. 题目档案
- **题目 ID**：`d07-sql-2`
- **所属课程**：Day 07 · SQL 连续登录与留存率 + Python 栈与单调栈
- **题型**：`SQL`（SQLite 3.49）
- **难度等级**：面试高频（参考面试基准时长：15 分钟）
- **内置数据集**：`logins`
- **判题规则**：顺序敏感=`True`，严格校验列名=`False`

## 2. 题目描述与业务目标
将每个用户在 `user_logins` 中最早登录日定义为首登日 `first_date`，按首登日统计：
- `first_date`、`new_users`（当日新增数）、`retained_d1_users`（次日留存数）、`d1_retention_rate`（留存率，保留 4 位小数）

按 `first_date` 升序排列。

## 3. 核心思路与易错提醒
`first_login AS f LEFT JOIN distinct_logins AS d1 ON f.user_id = d1.user_id AND d1.login_date = DATE(f.first_date, '+1 day')`，留存率写 `ROUND(1.0 * COUNT(d1.user_id) / COUNT(f.user_id), 4)`。

## 4. 数据表结构与样例数据
### 表 user_logins（登录日志表）
- 字段：`login_id`, `user_id`, `login_date`
- DDL：`CREATE TABLE user_logins (login_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL, login_date TEXT NOT NULL);`
| login_id | user_id | login_date |
| --- | --- | --- |
| 1 | U01 | 2026-03-01 |
| 2 | U01 | 2026-03-01 |
| 3 | U01 | 2026-03-02 |
| 4 | U01 | 2026-03-03 |
| 5 | U01 | 2026-03-06 |
（共 15 行，上表展示前 5 行）

## 5. 标准参考实现（SQLite 3.49）
```sql
WITH distinct_logins AS (
    SELECT DISTINCT user_id, login_date
    FROM user_logins
),
first_login AS (
    SELECT user_id, MIN(login_date) AS first_date
    FROM distinct_logins
    GROUP BY user_id
)
SELECT
    f.first_date,
    COUNT(f.user_id) AS new_users,
    COUNT(d1.user_id) AS retained_d1_users,
    ROUND(1.0 * COUNT(d1.user_id) / COUNT(f.user_id), 4) AS d1_retention_rate
FROM first_login AS f
LEFT JOIN distinct_logins AS d1
    ON f.user_id = d1.user_id
   AND d1.login_date = DATE(f.first_date, '+1 day')
GROUP BY f.first_date
ORDER BY f.first_date ASC;
```

## 6. 建议 GPT 生成的巩固变式方向
- 多表连接防坑：重点强化 `LEFT JOIN` 中把右表过滤条件写在 `ON` 还是 `WHERE` 的区别，以及 `COALESCE(..., 0)` 或反查 `IS NULL`。
- 分组聚合与条件统计：设计带脏数据（如 `cancelled` / `refunded` / `NULL`）的业务表，强化 `WHERE` 前置过滤与 `HAVING` 组后筛选或 `CASE WHEN` 行转列。
- 时间序列与留存/连登：设计日期间隔、复购周期、次日/7日留存或连续达标天数的变式场景，考察去重与边界日期处理。
- 题干必须写明表名（硬性要求）：在 `description` 题目描述中，必须用反引号明确告知本题需要查询的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
- 拆解与进阶二选一：若学习者本题得分 < 80 或有报错，优先出 1 道「拆解降维巩固题」；若已 S/A 级通过，出 1 道「大厂面试加压变式题」。
