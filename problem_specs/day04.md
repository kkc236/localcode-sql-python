# Day 04 课程专属阐述 · SQL 条件聚合与 CTE + Python 前缀和

## 1. 本课核心主题
- **副标题**：CASE WHEN 行转列、WITH CTE 流水线与前缀和思维
- **课程目标**：用 CASE WHEN 一行输出多列指标、用 CTE 告别套娃子查询，并掌握前缀和+哈希模板。
- **关联课件**：`slides/Day04_SQL条件聚合CTE与前缀和.pptx`

## 2. 本课现有练习题清单（共 4 题）
### 1. `d04-sql-1` · 用户订单状态透视表（CASE WHEN 条件聚合）（SQL / 进阶）
- 考察要点：补齐另外两列：`SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END)` 与 `SUM(CASE WHEN status = 'paid' THEN amount ELSE 0 END)`。
- 数据集：`ecommerce_core`

### 2. `d04-sql-2` · 用 CTE 找出总消费高于站内平均值的用户（SQL / 进阶）
- 考察要点：在外层加 `WHERE total_amount > (SELECT AVG(total_amount) FROM user_spend) ORDER BY total_amount DESC`。
- 数据集：`ecommerce_core`

### 3. `d04-py-1` · 和为 K 的连续子数组个数（PYTHON / 进阶）
- 考察要点：维护 `prefix` 和 `count_map`（记得初始化 `count_map[0] = 1`），每步 `ans += count_map[prefix - k]`，再 `count_map[prefix] += 1`。
- 入口函数：`subarray_sum`

### 4. `d04-py-2` · 除自身以外数组的乘积（PYTHON / 进阶）
- 考察要点：先从左往右扫一遍把左侧前缀积存入 `ans[i]`，再从右往左扫一遍乘上右侧后缀积。
- 入口函数：`product_except_self`

## 3. 本课可用内置 SQL 数据集（可直接复用，也可自建 `tables`）
- `ecommerce_core`：`users(user_id, user_name, city, register_date)` + `orders(order_id, user_id, category, amount, status, order_date)`（含 `cancelled` 脏订单）
- `logins`：`user_logins(login_id, user_id, login_date)`（含同日重复登录）
- `live_room`：`live_room_logs(log_id, user_id, enter_time, leave_time)`

## 4. 整课巩固出题建议
- 请围绕 **Day 04「SQL 条件聚合与 CTE + Python 前缀和」** 的核心知识点，设计 **2 道** 互补的巩固题（例如 1 道 SQL 业务变式 + 1 道 Python 算法巩固，或针对学习者薄弱题型连续出 2 道由浅入深的巩固题）。
- 避免照抄原题，请更换业务场景或加入 1～2 个真实大厂 DA/DE 面试高频边界陷阱。
- **题干必须写明表名（硬性要求）**：所有 SQL 题的 `description` 题目描述中，必须用反引号明确告知本题查询所涉及的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
