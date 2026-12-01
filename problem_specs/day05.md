# Day 05 课程专属阐述 · SQL 窗口函数（上）Top-N + Python 堆

## 1. 本课核心主题
- **副标题**：ROW_NUMBER / RANK / DENSE_RANK 与 heapq 小根堆 Top-K
- **课程目标**：攻克 SQL 面试出现率第一名的分组 Top-N 模板，并联动 Python heapq 海量 Top-K 思维。
- **关联课件**：`slides/Day05_SQL窗口TopN与Python堆.pptx`

## 2. 本课现有练习题清单（共 4 题）
### 1. `d05-sql-1` · 每个用户金额最高的那 1 笔订单（分组 Top-1）（SQL / 面试高频）
- 考察要点：窗口写 `PARTITION BY user_id ORDER BY amount DESC, order_date DESC`，外层取 `WHERE rn = 1`。
- 数据集：`ecommerce_core`

### 2. `d05-sql-2` · 每个商品类目金额前 2 高的订单（分组 Top-2）（SQL / 面试高频）
- 考察要点：外层筛选 `WHERE rn <= 2 ORDER BY category ASC, rn ASC`。
- 数据集：`ecommerce_core`

### 3. `d05-py-1` · 数组中的第 K 个最大元素（heapq）（PYTHON / 进阶）
- 考察要点：遍历 `nums`，每次 `heappush`，一旦 `len(min_heap) > k` 就 `heappop`，最终返回 `min_heap[0]`。
- 入口函数：`find_kth_largest`

### 4. `d05-py-2` · 前 K 个高频元素（Counter + heapq）（PYTHON / 面试高频）
- 考察要点：先用 `Counter(nums)` 统计频次，再把 `(cnt, num)` 推入容量为 `k` 的小根堆，最后取出堆中全部 `num`。
- 入口函数：`top_k_frequent`

## 3. 本课可用内置 SQL 数据集（可直接复用，也可自建 `tables`）
- `ecommerce_core`：`users(user_id, user_name, city, register_date)` + `orders(order_id, user_id, category, amount, status, order_date)`（含 `cancelled` 脏订单）
- `logins`：`user_logins(login_id, user_id, login_date)`（含同日重复登录）
- `live_room`：`live_room_logs(log_id, user_id, enter_time, leave_time)`

## 4. 整课巩固出题建议
- 请围绕 **Day 05「SQL 窗口函数（上）Top-N + Python 堆」** 的核心知识点，设计 **2 道** 互补的巩固题（例如 1 道 SQL 业务变式 + 1 道 Python 算法巩固，或针对学习者薄弱题型连续出 2 道由浅入深的巩固题）。
- 避免照抄原题，请更换业务场景或加入 1～2 个真实大厂 DA/DE 面试高频边界陷阱。
- **题干必须写明表名（硬性要求）**：所有 SQL 题的 `description` 题目描述中，必须用反引号明确告知本题查询所涉及的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
