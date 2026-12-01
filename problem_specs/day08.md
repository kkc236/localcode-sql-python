# Day 08 课程专属阐述 · SQL 同时在线峰值 + 贪心、扫描线与二分

## 1. 本课核心主题
- **副标题**：事件流 +1/-1 峰值、合并区间、会议室 II 与闭区间二分模板
- **课程目标**：用「排序 + 累加」彻底听懂扫描线与贪心区间合并，背熟永不死循环的二分查找模板。
- **关联课件**：`slides/Day08_SQL峰值与贪心扫描线二分.pptx`

## 2. 本课现有练习题清单（共 4 题）
### 1. `d08-sql-1` · 直播间最大同时在线人数（扫描线事件流）（SQL / 面试高频）
- 考察要点：对 `events` 使用 `SUM(delta) OVER (ORDER BY event_time ASC, delta DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`，外层取 `MAX(...)`。
- 数据集：`live_room`

### 2. `d08-py-1` · 合并重叠区间（贪心入门）（PYTHON / 面试高频）
- 考察要点：先按左端点排序，遍历时若 `start <= merged[-1][1]` 就更新右边界为 `max(merged[-1][1], end)`。
- 入口函数：`merge_intervals`

### 3. `d08-py-2` · 会议室 II（扫描线入门）（PYTHON / 面试高频）
- 考察要点：拆成 `(start, 1)` 与 `(end, -1)`，按 `(时间, delta)` 升序排序后累加取峰值。
- 入口函数：`min_meeting_rooms`

### 4. `d08-py-3` · 二分查找左边界（lower_bound 模板）（PYTHON / 进阶）
- 考察要点：闭区间 `left, right = 0, len(nums) - 1`，`while left <= right`，若 `nums[mid] >= target` 则 `right = mid - 1` 否则 `left = mid + 1`，最后返回 `left`。
- 入口函数：`lower_bound`

## 3. 本课可用内置 SQL 数据集（可直接复用，也可自建 `tables`）
- `ecommerce_core`：`users(user_id, user_name, city, register_date)` + `orders(order_id, user_id, category, amount, status, order_date)`（含 `cancelled` 脏订单）
- `logins`：`user_logins(login_id, user_id, login_date)`（含同日重复登录）
- `live_room`：`live_room_logs(log_id, user_id, enter_time, leave_time)`

## 4. 整课巩固出题建议
- 请围绕 **Day 08「SQL 同时在线峰值 + 贪心、扫描线与二分」** 的核心知识点，设计 **2 道** 互补的巩固题（例如 1 道 SQL 业务变式 + 1 道 Python 算法巩固，或针对学习者薄弱题型连续出 2 道由浅入深的巩固题）。
- 避免照抄原题，请更换业务场景或加入 1～2 个真实大厂 DA/DE 面试高频边界陷阱。
- **题干必须写明表名（硬性要求）**：所有 SQL 题的 `description` 题目描述中，必须用反引号明确告知本题查询所涉及的全部数据表英文表名（如 `orders`、`users` 或自定义表名），严禁省略表名。
