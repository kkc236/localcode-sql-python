# Day 02 课程专属阐述 · SQL 聚合统计与分组 + 复杂度直觉

## 1. 本课核心主题
- **副标题**：COUNT / SUM / AVG / GROUP BY / HAVING 与 O(n) 计数
- **课程目标**：把明细流水折叠为业务汇总报表，彻底分清 WHERE 与 HAVING，并建立 Python 复杂度直觉。
- **关联课件**：`slides/Day02_SQL分组聚合与复杂度.pptx`

## 2. 本课现有练习题清单（共 4 题）
### 1. `d02-sql-1` · 按商品类目统计销售业绩（SQL / 入门）
- 考察要点：先 `WHERE status = 'paid'` 筛掉取消单，再 `GROUP BY category`，最后 `ORDER BY total_sales DESC`。
- 数据集：`ecommerce_core`

### 2. `d02-sql-2` · 找出高价值大客户（HAVING 过滤）（SQL / 入门）
- 考察要点：`WHERE status = 'paid'` 放在 `GROUP BY user_id` 前，`HAVING SUM(amount) > 1000` 放在 `GROUP BY` 后。
- 数据集：`ecommerce_core`

### 3. `d02-sql-3` · 找出高复购用户及其平均客单价（SQL / 入门）
- 考察要点：使用 `WHERE status = 'paid' GROUP BY user_id HAVING COUNT(*) >= 2 ORDER BY avg_amount DESC`。
- 数据集：`ecommerce_core`

### 4. `d02-py-1` · 多数元素（字典计数 O(n) 热身）（PYTHON / 入门）
- 考察要点：用 `counts = Counter(nums)` 一次扫描统计各数字频次，找出 `cnt > len(nums) // 2` 的数字返回。
- 入口函数：`majority_element`

## 3. 本课可用内置 SQL 数据集（可直接复用，也可自建 `tables`）
- `ecommerce_core`：`users(user_id, user_name, city, register_date)` + `orders(order_id, user_id, category, amount, status, order_date)`（含 `cancelled` 脏订单）
- `logins`：`user_logins(login_id, user_id, login_date)`（含同日重复登录）
- `live_room`：`live_room_logs(log_id, user_id, enter_time, leave_time)`

## 4. 整课巩固出题建议
- 请围绕 **Day 02「SQL 聚合统计与分组 + 复杂度直觉」** 的核心知识点，设计 **2 道** 互补的巩固题（例如 1 道 SQL 业务变式 + 1 道 Python 算法巩固，或针对学习者薄弱题型连续出 2 道由浅入深的巩固题）。
- 避免照抄原题，请更换业务场景或加入 1～2 个真实大厂 DA/DE 面试高频边界陷阱。
- **题干必须写明表名（硬性要求）**：所有 SQL 题的 `description` 题目描述中，必须用反引号明确告知本题查询所涉及的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
