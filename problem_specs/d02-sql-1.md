# 题目专属阐述 · 按商品类目统计销售业绩

## 1. 题目档案
- **题目 ID**：`d02-sql-1`
- **所属课程**：Day 02 · SQL 聚合统计与分组 + 复杂度直觉
- **题型**：`SQL`（SQLite 3.49）
- **难度等级**：入门（参考面试基准时长：5 分钟）
- **内置数据集**：`ecommerce_core`
- **判题规则**：顺序敏感=`True`，严格校验列名=`False`

## 2. 题目描述与业务目标
统计 `orders` 表中**每个商品类目（`category`）**的已支付订单业绩。

**输出要求**：
- 输出 4 列：`category`、订单数 `order_cnt`、总销售额 `total_sales`、最高单笔金额 `max_amount`
- 仅统计 `status = 'paid'` 的订单
- 按总销售额从高到低排序

## 3. 核心思路与易错提醒
先 `WHERE status = 'paid'` 筛掉取消单，再 `GROUP BY category`，最后 `ORDER BY total_sales DESC`。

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
    category,
    COUNT(*) AS order_cnt,
    SUM(amount) AS total_sales,
    MAX(amount) AS max_amount
FROM orders
WHERE status = 'paid'
GROUP BY category
ORDER BY total_sales DESC;
```

## 6. 建议 GPT 生成的巩固变式方向
- 分组聚合与条件统计：设计带脏数据（如 `cancelled` / `refunded` / `NULL`）的业务表，强化 `WHERE` 前置过滤与 `HAVING` 组后筛选或 `CASE WHEN` 行转列。
- 题干必须写明表名（硬性要求）：在 `description` 题目描述中，必须用反引号明确告知本题需要查询的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
- 拆解与进阶二选一：若学习者本题得分 < 80 或有报错，优先出 1 道「拆解降维巩固题」；若已 S/A 级通过，出 1 道「大厂面试加压变式题」。
