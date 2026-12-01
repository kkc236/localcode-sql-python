# Day 06 课程专属阐述 · SQL 偏移与滚动窗口 + Python 滑窗与双指针

## 1. 本课核心主题
- **副标题**：LAG / LEAD 复购间隔、ROWS BETWEEN 滚动均值与 O(n) 滑窗
- **课程目标**：计算复购周期、历史累计与滚动指标，同步掌握滑动窗口与对撞双指针通用模板。
- **关联课件**：`slides/Day06_SQL滚动窗口与滑窗双指针.pptx`

## 2. 本课现有练习题清单（共 4 题）
### 1. `d06-sql-1` · 计算用户相邻两笔订单的复购间隔天数（LAG）（SQL / 面试高频）
- 考察要点：在外层过滤 `WHERE prev_order_date IS NOT NULL ORDER BY user_id ASC, order_date ASC`。
- 数据集：`ecommerce_core`

### 2. `d06-sql-2` · 用户历史累计消费与近 2 单滚动均价（SQL / 面试高频）
- 考察要点：补上滚动均价列：`ROUND(AVG(amount) OVER (PARTITION BY user_id ORDER BY order_date ASC, order_id ASC ROWS BETWEEN 1 PRECEDING AND CURRENT ROW), 2) AS rolling_2_avg`。
- 数据集：`ecommerce_core`

### 3. `d06-py-1` · 无重复字符的最长子串（滑动窗口）（PYTHON / 进阶）
- 考察要点：维护 `window = set()` 与 `left = 0`。右指针吃进 `ch` 时 `while ch in window` 不断移除 `s[left]` 并 `left += 1`，更新 `best = max(best, right - left + 1)`。
- 入口函数：`length_of_longest_substring`

### 4. `d06-py-2` · 盛最多水的容器（对撞双指针）（PYTHON / 进阶）
- 考察要点：左右指针从两端向中间逼近，每步计算 `(right - left) * min(height[left], height[right])`，然后移动**较短的那一端**！
- 入口函数：`max_area`

## 3. 本课可用内置 SQL 数据集（可直接复用，也可自建 `tables`）
- `ecommerce_core`：`users(user_id, user_name, city, register_date)` + `orders(order_id, user_id, category, amount, status, order_date)`（含 `cancelled` 脏订单）
- `logins`：`user_logins(login_id, user_id, login_date)`（含同日重复登录）
- `live_room`：`live_room_logs(log_id, user_id, enter_time, leave_time)`

## 4. 整课巩固出题建议
- 请围绕 **Day 06「SQL 偏移与滚动窗口 + Python 滑窗与双指针」** 的核心知识点，设计 **2 道** 互补的巩固题（例如 1 道 SQL 业务变式 + 1 道 Python 算法巩固，或针对学习者薄弱题型连续出 2 道由浅入深的巩固题）。
- 避免照抄原题，请更换业务场景或加入 1～2 个真实大厂 DA/DE 面试高频边界陷阱。
- **题干必须写明表名（硬性要求）**：所有 SQL 题的 `description` 题目描述中，必须用反引号明确告知本题查询所涉及的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
