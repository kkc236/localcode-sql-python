# 题目专属阐述 · 连续登录至少 3 天的用户（锚点法）

## 1. 题目档案
- **题目 ID**：`d07-sql-1`
- **所属课程**：Day 07 · SQL 连续登录与留存率 + Python 栈与单调栈
- **题型**：`SQL`（SQLite 3.49）
- **难度等级**：面试高频（参考面试基准时长：15 分钟）
- **内置数据集**：`logins`
- **判题规则**：顺序敏感=`True`，严格校验列名=`False`

## 2. 题目描述与业务目标
给定 `user_logins(login_id, user_id, login_date)`（注意同一用户一天可能登多次），找出**最大连续登录天数 >= 3 天**的用户及其最大连续天数。

**输出要求**：输出 `user_id, max_consecutive_days`，按 `max_consecutive_days` 降序、`user_id` 升序排列。

## 3. 核心思路与易错提醒
去重后构造锚点 `DATE(login_date, '-' || ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) || ' day')`，按 `(user_id, grp_anchor)` 统计 `COUNT(*)`，再按 `user_id` 取 `MAX(...) HAVING >= 3`。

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
numbered AS (
    SELECT
        user_id, login_date,
        DATE(login_date, '-' || ROW_NUMBER() OVER (
            PARTITION BY user_id ORDER BY login_date
        ) || ' day') AS grp_anchor
    FROM distinct_logins
),
streaks AS (
    SELECT user_id, COUNT(*) AS streak_days
    FROM numbered
    GROUP BY user_id, grp_anchor
)
SELECT user_id, MAX(streak_days) AS max_consecutive_days
FROM streaks
GROUP BY user_id
HAVING MAX(streak_days) >= 3
ORDER BY max_consecutive_days DESC, user_id ASC;
```

## 6. 建议 GPT 生成的巩固变式方向
- 窗口函数变式：保留分组 Top-N / 排名 / 滚动窗口结构，换一个新业务维度（如按城市/渠道/月份分组，或比较 `ROW_NUMBER` vs `DENSE_RANK` 并列处理）。
- 分组聚合与条件统计：设计带脏数据（如 `cancelled` / `refunded` / `NULL`）的业务表，强化 `WHERE` 前置过滤与 `HAVING` 组后筛选或 `CASE WHEN` 行转列。
- 时间序列与留存/连登：设计日期间隔、复购周期、次日/7日留存或连续达标天数的变式场景，考察去重与边界日期处理。
- 题干必须写明表名（硬性要求）：在 `description` 题目描述中，必须用反引号明确告知本题需要查询的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
- 拆解与进阶二选一：若学习者本题得分 < 80 或有报错，优先出 1 道「拆解降维巩固题」；若已 S/A 级通过，出 1 道「大厂面试加压变式题」。
