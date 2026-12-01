# 题目专属阐述 · 直播间最大同时在线人数（扫描线事件流）

## 1. 题目档案
- **题目 ID**：`d08-sql-1`
- **所属课程**：Day 08 · SQL 同时在线峰值 + 贪心、扫描线与二分
- **题型**：`SQL`（SQLite 3.49）
- **难度等级**：面试高频（参考面试基准时长：15 分钟）
- **内置数据集**：`live_room`
- **判题规则**：顺序敏感=`False`，严格校验列名=`False`

## 2. 题目描述与业务目标
给定 `live_room_logs(log_id, user_id, enter_time, leave_time)`，求历史**最大同时在线人数**（输出 1 行 1 列 `peak_online_users`；同秒进出按先算进 `+1` 再算出 `-1`）。

## 3. 核心思路与易错提醒
对 `events` 使用 `SUM(delta) OVER (ORDER BY event_time ASC, delta DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`，外层取 `MAX(...)`。

## 4. 数据表结构与样例数据
### 表 live_room_logs（直播间进出日志）
- 字段：`log_id`, `user_id`, `enter_time`, `leave_time`
- DDL：`CREATE TABLE live_room_logs (log_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL, enter_time TEXT NOT NULL, leave_time TEXT NOT NULL);`
| log_id | user_id | enter_time | leave_time |
| --- | --- | --- | --- |
| 1 | U01 | 2026-03-10 20:00:00 | 2026-03-10 20:30:00 |
| 2 | U02 | 2026-03-10 20:05:00 | 2026-03-10 20:20:00 |
| 3 | U03 | 2026-03-10 20:10:00 | 2026-03-10 20:40:00 |
| 4 | U04 | 2026-03-10 20:15:00 | 2026-03-10 20:25:00 |
| 5 | U05 | 2026-03-10 20:30:00 | 2026-03-10 20:50:00 |

## 5. 标准参考实现（SQLite 3.49）
```sql
WITH events AS (
    SELECT enter_time AS event_time, 1 AS delta FROM live_room_logs
    UNION ALL
    SELECT leave_time AS event_time, -1 AS delta FROM live_room_logs
),
running_online AS (
    SELECT
        SUM(delta) OVER (
            ORDER BY event_time ASC, delta DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS online_cnt
    FROM events
)
SELECT MAX(online_cnt) AS peak_online_users
FROM running_online;
```

## 6. 建议 GPT 生成的巩固变式方向
- 窗口函数变式：保留分组 Top-N / 排名 / 滚动窗口结构，换一个新业务维度（如按城市/渠道/月份分组，或比较 `ROW_NUMBER` vs `DENSE_RANK` 并列处理）。
- 题干必须写明表名（硬性要求）：在 `description` 题目描述中，必须用反引号明确告知本题需要查询的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
- 拆解与进阶二选一：若学习者本题得分 < 80 或有报错，优先出 1 道「拆解降维巩固题」；若已 S/A 级通过，出 1 道「大厂面试加压变式题」。
