# Day 07 课程专属阐述 · SQL 连续登录与留存率 + Python 栈与单调栈

## 1. 本课核心主题
- **副标题**：日期减序号锚点法、次日留存口径与单调栈 O(n) 模板
- **课程目标**：拿下大厂高频业务大题「连续登录」与「留存率」，并吃透括号匹配与单调栈模板。
- **关联课件**：`slides/Day07_SQL连登留存与单调栈.pptx`

## 2. 本课现有练习题清单（共 4 题）
### 1. `d07-sql-1` · 连续登录至少 3 天的用户（锚点法）（SQL / 面试高频）
- 考察要点：去重后构造锚点 `DATE(login_date, '-' || ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) || ' day')`，按 `(user_id, grp_anchor)` 统计 `COUNT(*)`，再按 `user_id` 取 `MAX(...) HAVING >= 3`。
- 数据集：`logins`

### 2. `d07-sql-2` · 计算每日新用户的次日留存率（SQL / 面试高频）
- 考察要点：`first_login AS f LEFT JOIN distinct_logins AS d1 ON f.user_id = d1.user_id AND d1.login_date = DATE(f.first_date, '+1 day')`，留存率写 `ROUND(1.0 * COUNT(d1.user_id) / COUNT(f.user_id), 4)`。
- 数据集：`logins`

### 3. `d07-py-1` · 有效的括号（栈）（PYTHON / 入门）
- 考察要点：左括号入栈，右括号核对栈顶配对后弹栈，最终返回 `not stack`。
- 入口函数：`is_valid_parentheses`

### 4. `d07-py-2` · 每日温度（单调栈模板题）（PYTHON / 面试高频）
- 考察要点：栈存下标，保持温度单调递减；当 `temp > temperatures[stack[-1]]` 时弹出 `prev` 并记录 `ans[prev] = i - prev`。
- 入口函数：`daily_temperatures`

## 3. 本课可用内置 SQL 数据集（可直接复用，也可自建 `tables`）
- `ecommerce_core`：`users(user_id, user_name, city, register_date)` + `orders(order_id, user_id, category, amount, status, order_date)`（含 `cancelled` 脏订单）
- `logins`：`user_logins(login_id, user_id, login_date)`（含同日重复登录）
- `live_room`：`live_room_logs(log_id, user_id, enter_time, leave_time)`

## 4. 整课巩固出题建议
- 请围绕 **Day 07「SQL 连续登录与留存率 + Python 栈与单调栈」** 的核心知识点，设计 **2 道** 互补的巩固题（例如 1 道 SQL 业务变式 + 1 道 Python 算法巩固，或针对学习者薄弱题型连续出 2 道由浅入深的巩固题）。
- 避免照抄原题，请更换业务场景或加入 1～2 个真实大厂 DA/DE 面试高频边界陷阱。
- **题干必须写明表名（硬性要求）**：所有 SQL 题的 `description` 题目描述中，必须用反引号明确告知本题查询所涉及的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
