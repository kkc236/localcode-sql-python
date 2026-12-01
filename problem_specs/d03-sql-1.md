# 题目专属阐述 · 统计所有注册用户消费（含未下单用户）

## 1. 题目档案
- **题目 ID**：`d03-sql-1`
- **所属课程**：Day 03 · SQL 多表连接 (JOIN) + Python 哈希表降维
- **题型**：`SQL`（SQLite 3.49）
- **难度等级**：进阶（参考面试基准时长：10 分钟）
- **内置数据集**：`ecommerce_core`
- **判题规则**：顺序敏感=`True`，严格校验列名=`False`

## 2. 题目描述与业务目标
关联 `users` 表与 `orders` 表，查询 `users` 表中**全部注册用户**（包括从未下过单的小华 `U05`）的已支付订单数与总消费。

**输出要求**：
- 输出 4 列：`user_id`, `user_name`, `paid_cnt`, `total_amount`
- 未下单用户的订单数与总金额均显示 `0`
- 按 `total_amount` 降序、`user_id` 升序排列

## 3. 核心思路与易错提醒
右表过滤 `o.status = 'paid'` 必须放在 `LEFT JOIN ... ON u.user_id = o.user_id AND o.status = 'paid'` 中，不能放在 `WHERE` 里！

## 4. 数据表结构与样例数据
### 表 users（用户表）
- 字段：`user_id`, `user_name`, `city`, `register_date`
- DDL：`CREATE TABLE users (user_id TEXT PRIMARY KEY, user_name TEXT NOT NULL, city TEXT NOT NULL, register_date TEXT NOT NULL);`
| user_id | user_name | city | register_date |
| --- | --- | --- | --- |
| U01 | 小明 | 上海 | 2026-01-10 |
| U02 | 小红 | 北京 | 2026-01-12 |
| U03 | 小刚 | 上海 | 2026-02-01 |
| U04 | 小丽 | 深圳 | 2026-02-15 |
| U05 | 小华 | 北京 | 2026-03-01 |

### 表 orders（订单表）
- 字段：`order_id`, `user_id`, `category`, `amount`, `status`, `order_date`
- DDL：`CREATE TABLE orders (order_id INTEGER PRIMARY KEY, user_id TEXT NOT NULL, category TEXT NOT NULL, amount REAL NOT NULL, status TEXT NOT NULL, order_date TEXT NOT NULL);`
| order_id | user_id | category | amount | status | order_date |
| --- | --- | --- | --- | --- | --- |
| 101 | U01 | 数码 | 800 | paid | 2026-02-15 |
| 102 | U02 | 服饰 | 350 | paid | 2026-03-05 |
| 103 | U01 | 服饰 | 220 | paid | 2026-03-10 |
| 104 | U03 | 食品 | 120 | cancelled | 2026-03-12 |
| 105 | U02 | 数码 | 1500 | paid | 2026-03-18 |
（共 8 行，上表展示前 5 行）

## 5. 标准参考实现（SQLite 3.49）
```sql
SELECT
    u.user_id,
    u.user_name,
    COUNT(o.order_id) AS paid_cnt,
    COALESCE(SUM(o.amount), 0) AS total_amount
FROM users AS u
LEFT JOIN orders AS o
    ON u.user_id = o.user_id
   AND o.status = 'paid'
GROUP BY u.user_id, u.user_name
ORDER BY total_amount DESC, u.user_id ASC;
```

## 6. 建议 GPT 生成的巩固变式方向
- 多表连接防坑：重点强化 `LEFT JOIN` 中把右表过滤条件写在 `ON` 还是 `WHERE` 的区别，以及 `COALESCE(..., 0)` 或反查 `IS NULL`。
- 分组聚合与条件统计：设计带脏数据（如 `cancelled` / `refunded` / `NULL`）的业务表，强化 `WHERE` 前置过滤与 `HAVING` 组后筛选或 `CASE WHEN` 行转列。
- 题干必须写明表名（硬性要求）：在 `description` 题目描述中，必须用反引号明确告知本题需要查询的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
- 拆解与进阶二选一：若学习者本题得分 < 80 或有报错，优先出 1 道「拆解降维巩固题」；若已 S/A 级通过，出 1 道「大厂面试加压变式题」。
