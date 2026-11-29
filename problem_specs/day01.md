# Day 01 课程专属阐述 · SQL 零基础起跑：单表查询四件套

## 1. 本课核心主题
- **副标题**：SELECT / FROM / WHERE / ORDER BY / LIMIT 与执行顺序
- **课程目标**：从 Excel 直觉出发，写出人生第一批标准 SQL 查询，避开引号、NULL 与别名顺序陷阱。
- **关联课件**：`slides/Day01_SQL零基础单表查询.pptx`

## 2. 本课现有练习题清单（共 3 题）
### 1. `d01-sql-1` · 筛选目标城市用户（SQL / 入门）
- 考察要点：使用 `city IN ('上海', '北京')`，排序用 `ORDER BY register_date ASC`。
- 数据集：`ecommerce_core`

### 2. `d01-sql-2` · 寻找大客户的最高一笔单（SQL / 入门）
- 考察要点：用 `AND` 组合 `user_id = 'U01' AND status = 'paid'`，配合 `ORDER BY amount DESC LIMIT 1`。
- 数据集：`ecommerce_core`

### 3. `d01-sql-3` · 计算 9 折后金额并筛选（执行顺序）（SQL / 入门）
- 考察要点：`WHERE` 先于 `SELECT` 执行，所以 `WHERE` 里必须写原始表达式 `amount * 0.9 >= 400`；`ORDER BY` 在 `SELECT` 后执行，可写 `discounted_price DESC`。
- 数据集：`ecommerce_core`

## 3. 本课可用内置 SQL 数据集（可直接复用，也可自建 `tables`）
- `ecommerce_core`：`users(user_id, user_name, city, register_date)` + `orders(order_id, user_id, category, amount, status, order_date)`（含 `cancelled` 脏订单）
- `logins`：`user_logins(login_id, user_id, login_date)`（含同日重复登录）
- `live_room`：`live_room_logs(log_id, user_id, enter_time, leave_time)`

## 4. 整课巩固出题建议
- 请围绕 **Day 01「SQL 零基础起跑：单表查询四件套」** 的核心知识点，设计 **2 道** 互补的巩固题（例如 1 道 SQL 业务变式 + 1 道 Python 算法巩固，或针对学习者薄弱题型连续出 2 道由浅入深的巩固题）。
- 避免照抄原题，请更换业务场景或加入 1～2 个真实大厂 DA/DE 面试高频边界陷阱。
