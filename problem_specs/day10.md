# Day 10 课程专属阐述 · 动态规划五步法 + RFM 综合建模与冲刺

## 1. 本课核心主题
- **副标题**：线性 DP、完全背包、RFM 用户分层与实习面试 Checklist
- **课程目标**：10 天收官：用五步法拿下经典动态规划，独立完成 RFM 分层压轴 SQL，准备冲刺 Offer。
- **关联课件**：`slides/Day10_动态规划与实习综合冲刺.pptx`

## 2. 本课现有练习题清单（共 3 题）
### 1. `d10-sql-1` · 压轴综合：电商 RFM 用户价值分层模型（SQL / 面试高频）
- 考察要点：在外层 `SELECT` 加上 `CASE WHEN monetary >= 1000 AND freq >= 2 THEN '核心高价值' WHEN monetary >= 500 THEN '潜力成长' ELSE '待激活' END AS user_tier`。
- 数据集：`ecommerce_core`

### 2. `d10-py-1` · 最大连续子数组和（线性 DP）（PYTHON / 面试高频）
- 考察要点：初始化 `cur = best = nums[0]`，遍历后续每个 `x` 执行 `cur = max(x, cur + x)` 并更新 `best = max(best, cur)`。
- 入口函数：`max_subarray`

### 3. `d10-py-2` · 零钱兑换（完全背包 DP）（PYTHON / 面试高频）
- 考察要点：建表 `dp = [amount + 1] * (amount + 1)` 且 `dp[0] = 0`。外层 `x` 从 `1` 到 `amount`，内层枚举 `c in coins`，若 `x >= c` 则 `dp[x] = min(dp[x], dp[x - c] + 1)`。
- 入口函数：`coin_change`

## 3. 本课可用内置 SQL 数据集（可直接复用，也可自建 `tables`）
- `ecommerce_core`：`users(user_id, user_name, city, register_date)` + `orders(order_id, user_id, category, amount, status, order_date)`（含 `cancelled` 脏订单）
- `logins`：`user_logins(login_id, user_id, login_date)`（含同日重复登录）
- `live_room`：`live_room_logs(log_id, user_id, enter_time, leave_time)`

## 4. 整课巩固出题建议
- 请围绕 **Day 10「动态规划五步法 + RFM 综合建模与冲刺」** 的核心知识点，设计 **2 道** 互补的巩固题（例如 1 道 SQL 业务变式 + 1 道 Python 算法巩固，或针对学习者薄弱题型连续出 2 道由浅入深的巩固题）。
- 避免照抄原题，请更换业务场景或加入 1～2 个真实大厂 DA/DE 面试高频边界陷阱。
- **题干必须写明表名（硬性要求）**：所有 SQL 题的 `description` 题目描述中，必须用反引号明确告知本题查询所涉及的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
