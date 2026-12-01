# Day 03 课程专属阐述 · SQL 多表连接 (JOIN) + Python 哈希表降维

## 1. 本课核心主题
- **副标题**：INNER / LEFT JOIN、ON vs WHERE 陷阱与 dict/set O(n) 降维
- **课程目标**：掌握多表拼接与反查 IS NULL 技巧，并用哈希表将嵌套循环 O(n^2) 降维到 O(n)。
- **关联课件**：`slides/Day03_SQL多表连接与哈希表.pptx`

## 2. 本课现有练习题清单（共 4 题）
### 1. `d03-sql-1` · 统计所有注册用户消费（含未下单用户）（SQL / 进阶）
- 考察要点：右表过滤 `o.status = 'paid'` 必须放在 `LEFT JOIN ... ON u.user_id = o.user_id AND o.status = 'paid'` 中，不能放在 `WHERE` 里！
- 数据集：`ecommerce_core`

### 2. `d03-sql-2` · 反查从未买过「数码」商品的用户（SQL / 进阶）
- 考察要点：在 `ON` 里写 `u.user_id = o.user_id AND o.category = '数码' AND o.status = 'paid'`，外层写 `WHERE o.order_id IS NULL`。
- 数据集：`ecommerce_core`

### 3. `d03-py-1` · 两数之和（Two Sum）（PYTHON / 入门）
- 考察要点：用字典 `seen = {}` 记录 `{数值: 下标}`，遍历时 O(1) 检查 `target - x` 是否在 `seen` 中。
- 入口函数：`two_sum`

### 4. `d03-py-2` · 字母异位词分组（Group Anagrams）（PYTHON / 进阶）
- 考察要点：把每个单词按字母排序后的结果 `"".join(sorted(word))` 作为字典 `buckets` 的 Key，同组异位词自动落进同一个列表！
- 入口函数：`group_anagrams`

## 3. 本课可用内置 SQL 数据集（可直接复用，也可自建 `tables`）
- `ecommerce_core`：`users(user_id, user_name, city, register_date)` + `orders(order_id, user_id, category, amount, status, order_date)`（含 `cancelled` 脏订单）
- `logins`：`user_logins(login_id, user_id, login_date)`（含同日重复登录）
- `live_room`：`live_room_logs(log_id, user_id, enter_time, leave_time)`

## 4. 整课巩固出题建议
- 请围绕 **Day 03「SQL 多表连接 (JOIN) + Python 哈希表降维」** 的核心知识点，设计 **2 道** 互补的巩固题（例如 1 道 SQL 业务变式 + 1 道 Python 算法巩固，或针对学习者薄弱题型连续出 2 道由浅入深的巩固题）。
- 避免照抄原题，请更换业务场景或加入 1～2 个真实大厂 DA/DE 面试高频边界陷阱。
- **题干必须写明表名（硬性要求）**：所有 SQL 题的 `description` 题目描述中，必须用反引号明确告知本题查询所涉及的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
