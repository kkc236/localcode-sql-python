# Day 09 课程专属阐述 · SQL 索引调优与数仓分层 + 图搜索与拓扑排序

## 1. 本课核心主题
- **副标题**：B+Tree 最左前缀、ODS-ADS 四层宽表、网格 DFS 与 DAG 调度
- **课程目标**：补齐索引调优与数仓分层工程视野，掌握网格 DFS 岛屿计数与数仓任务拓扑排序。
- **关联课件**：`slides/Day09_SQL调优数仓与图拓扑排序.pptx`

## 2. 本课现有练习题清单（共 4 题）
### 1. `d09-sql-1` · DWS 宽表构建：城市 × 类目交叉销售汇总（SQL / 进阶）
- 考察要点：加上 `WHERE o.status = 'paid' GROUP BY u.city, o.category ORDER BY total_sales DESC, u.city ASC, o.category ASC`。
- 数据集：`ecommerce_core`

### 2. `d09-sql-2` · 城市维度营收看板（下单人数与人均消费）（SQL / 进阶）
- 考察要点：补上 `WHERE o.status = 'paid' GROUP BY u.city ORDER BY total_sales DESC`。
- 数据集：`ecommerce_core`

### 3. `d09-py-1` · 岛屿数量（网格 DFS）（PYTHON / 面试高频）
- 考察要点：遍历每个格子，遇到 `'1'` 就让 `ans += 1` 并启动四方向递归 `dfs(r, c)` 把整座岛沉成 `'0'`。
- 入口函数：`num_islands`

### 4. `d09-py-2` · 数仓任务 DAG 拓扑排序（Kahn 算法）（PYTHON / 面试高频）
- 考察要点：统计入度 `indegree`，将所有入度 0 的节点入队，循环弹出并把下游入度减 1；最后判断 `len(order) == num_tasks`。
- 入口函数：`topo_sort`

## 3. 本课可用内置 SQL 数据集（可直接复用，也可自建 `tables`）
- `ecommerce_core`：`users(user_id, user_name, city, register_date)` + `orders(order_id, user_id, category, amount, status, order_date)`（含 `cancelled` 脏订单）
- `logins`：`user_logins(login_id, user_id, login_date)`（含同日重复登录）
- `live_room`：`live_room_logs(log_id, user_id, enter_time, leave_time)`

## 4. 整课巩固出题建议
- 请围绕 **Day 09「SQL 索引调优与数仓分层 + 图搜索与拓扑排序」** 的核心知识点，设计 **2 道** 互补的巩固题（例如 1 道 SQL 业务变式 + 1 道 Python 算法巩固，或针对学习者薄弱题型连续出 2 道由浅入深的巩固题）。
- 避免照抄原题，请更换业务场景或加入 1～2 个真实大厂 DA/DE 面试高频边界陷阱。
- **题干必须写明表名（硬性要求）**：所有 SQL 题的 `description` 题目描述中，必须用反引号明确告知本题查询所涉及的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
