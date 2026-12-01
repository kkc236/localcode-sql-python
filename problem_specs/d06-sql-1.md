# 题目专属阐述 · 计算用户相邻两笔订单的复购间隔天数（LAG）

## 1. 题目档案
- **题目 ID**：`d06-sql-1`
- **所属课程**：Day 06 · SQL 偏移与滚动窗口 + Python 滑窗与双指针
- **题型**：`SQL`（SQLite 3.49）
- **难度等级**：面试高频（参考面试基准时长：15 分钟）
- **内置数据集**：`ecommerce_core`
- **判题规则**：顺序敏感=`True`，严格校验列名=`False`

## 2. 题目描述与业务目标
对 `orders` 表中的已支付订单，按用户分组、下单日期升序，使用 `LAG()` 计算每个用户**相邻两笔订单间隔的天数**（跳过没有上一笔订单的首单）。

**输出要求**：输出 `user_id, order_id, prev_order_date, order_date, days_gap`，按 `user_id` 升序、`order_date` 升序排列。

*提示：SQLite 计算两日期相差整数天：`CAST(JULIANDAY(d2) - JULIANDAY(d1) AS INTEGER)`。*

## 3. 核心思路与易错提醒
在外层过滤 `WHERE prev_order_date IS NOT NULL ORDER BY user_id ASC, order_date ASC`。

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
WITH with_prev AS (
    SELECT
        user_id, order_id, order_date,
        LAG(order_date, 1) OVER (
            PARTITION BY user_id
            ORDER BY order_date ASC, order_id ASC
        ) AS prev_order_date
    FROM orders
    WHERE status = 'paid'
)
SELECT
    user_id, order_id, prev_order_date, order_date,
    CAST(JULIANDAY(order_date) - JULIANDAY(prev_order_date) AS INTEGER) AS days_gap
FROM with_prev
WHERE prev_order_date IS NOT NULL
ORDER BY user_id ASC, order_date ASC;
```

## 6. 建议 GPT 生成的巩固变式方向
- 窗口函数变式：保留分组 Top-N / 排名 / 滚动窗口结构，换一个新业务维度（如按城市/渠道/月份分组，或比较 `ROW_NUMBER` vs `DENSE_RANK` 并列处理）。
- 时间序列与留存/连登：设计日期间隔、复购周期、次日/7日留存或连续达标天数的变式场景，考察去重与边界日期处理。
- 题干必须写明表名（硬性要求）：在 `description` 题目描述中，必须用反引号明确告知本题需要查询的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
- 拆解与进阶二选一：若学习者本题得分 < 80 或有报错，优先出 1 道「拆解降维巩固题」；若已 S/A 级通过，出 1 道「大厂面试加压变式题」。
