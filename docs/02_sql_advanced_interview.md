# 第二篇：SQL 实习面试核心进阶（DA / DE 双修通关）

> **本篇目标**：打通实习笔面试**真正拉开差距**的三大板块：
> 1. **CTE 与窗口函数全家桶**（占 SQL 笔面试 60%+）
> 2. **大厂高频 5 大业务模型**（连登、留存、会话、同时在线峰值、空值避坑）
> 3. **性能调优、索引原理与数仓建模入门**（数据开发必考，数据分析加分王牌）

---

## 第 1 课：CTE（`WITH` 语句）——像写 Python 变量一样写 SQL

当你遇到复杂需求（比如“先算每个用户的总消费，再算全站人均消费，最后挑出高于人均的用户”）时，层层嵌套子查询会让人抓狂。

**CTE（Common Table Expression，公共表表达式）** 允许你用 `WITH` 给每一步中间表起名字，**从上往下流水线式写 SQL**：

```sql
WITH user_spend AS (
    -- 第 1 步：算出每个用户的已支付总消费
    SELECT
        user_id,
        SUM(amount) AS total_amount
    FROM orders
    WHERE status = 'paid'
    GROUP BY user_id
),
avg_spend AS (
    -- 第 2 步：算出所有下单用户的平均总消费
    SELECT AVG(total_amount) AS avg_amount
    FROM user_spend
)
-- 第 3 步：找出消费高于平均值的用户
SELECT
    us.user_id,
    us.total_amount,
    ROUND(a.avg_amount, 2) AS avg_amount
FROM user_spend AS us
CROSS JOIN avg_spend AS a
WHERE us.total_amount > a.avg_amount;
```

> **核心优势**：思路像写 Python 脚本一样清晰，面试官一眼就能看懂你的逻辑，就算写错一小步也极容易排查！

---

## 第 2 课：窗口函数全家桶（SQL 面试的绝对分水岭）

### 2.1 一句话听懂窗口函数和 `GROUP BY` 的区别

- **`GROUP BY`**：把每组多行**压缩折叠成 1 行**（明细丢了，比如原来 3 笔订单缩成 1 行总和）。
- **窗口函数 `OVER (...)`**：**保留原来的每一行明细**，同时在每行旁边贴上一列“本组汇总 / 排名 / 上一行数据”的标签！

基本语法：
```sql
函数名() OVER (
    PARTITION BY 分组列      -- 相当于按哪列划分“窗口”（可省略，表示全表一个大窗口）
    ORDER BY 排序列          -- 窗口内按什么顺序排
    ROWS BETWEEN ...         -- 可选：指定滑动窗口范围（比如前 2 行到当前行）
)
```

---

### 2.2 排序窗口：`ROW_NUMBER` vs `RANK` vs `DENSE_RANK`

假设某用户 4 笔订单金额为 `1000, 800, 800, 500`，按金额降序排名：

| 函数 | 排名结果 | 记忆口诀 | 典型用途 |
| :--- | :--- | :--- | :--- |
| `ROW_NUMBER()` | `1, 2, 3, 4` | **强制不并列**（连号） | 取每组唯一 Top-1、数据去重 |
| `RANK()` | `1, 2, 2, 4` | **并列跳号**（像奥运奖牌） | 竞赛榜单 |
| `DENSE_RANK()` | `1, 2, 2, 3` | **并列不跳号**（致密排名） | “销售额前 3 高的档位” |

#### 🔥 高频模板 1：分组 Top-N（面试出现率第一名！）

**题目**：找出**每个用户金额最高的那 1 笔已支付订单**（金额相同时取下单日期更晚的那笔）。

**两步固定套路**：
1. 先用 CTE + `ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY amount DESC, order_date DESC)` 给每个用户的订单打上组内序号 `rn`；
2. 外层过滤 `WHERE rn = 1`（如果求 Top-3，只需改成 `WHERE rn <= 3`！）。

```sql
WITH ranked_orders AS (
    SELECT
        user_id,
        order_id,
        amount,
        order_date,
        ROW_NUMBER() OVER (
            PARTITION BY user_id
            ORDER BY amount DESC, order_date DESC
        ) AS rn
    FROM orders
    WHERE status = 'paid'
)
SELECT user_id, order_id, amount, order_date
FROM ranked_orders
WHERE rn = 1;
```

*(⚠️ 注意：窗口函数不能直接写在 `WHERE` 里！必须先包进 CTE 或子查询，再在外层 `WHERE rn = 1`。)*

---

### 2.3 偏移窗口：`LAG()` 与 `LEAD()`（看上一行 / 下一行）

- `LAG(col, n, default)`：取当前窗口内**往前第 `n` 行**的值（默认 `n = 1`）。
- `LEAD(col, n, default)`：取当前窗口内**往后第 `n` 行**的值。

**典型场景**：计算每个用户**相邻两笔已支付订单间隔了多少天**（分析复购周期），或者算**月度销售额环比增长率**！

```sql
WITH order_with_prev AS (
    SELECT
        user_id,
        order_id,
        order_date,
        LAG(order_date, 1) OVER (
            PARTITION BY user_id
            ORDER BY order_date ASC, order_id ASC
        ) AS prev_order_date
    FROM orders
    WHERE status = 'paid'
)
SELECT
    user_id,
    order_id,
    prev_order_date,
    order_date,
    -- SQLite 用 JULIANDAY 相减；MySQL 用 DATEDIFF(order_date, prev_order_date)；PostgreSQL 用 order_date::date - prev_order_date::date
    CAST(JULIANDAY(order_date) - JULIANDAY(prev_order_date) AS INTEGER) AS days_gap
FROM order_with_prev
WHERE prev_order_date IS NOT NULL;
```

---

### 2.4 聚合窗口：累计值与滚动均值（对应 Python 前缀和 & 滑动窗口）

在 `SUM()` / `AVG()` 后面加上 `OVER (...)`，就能在不折叠明细的前提下算累计值和滚动指标：

```sql
-- 按日期统计每个用户的“历史累计消费”以及“最近 2 笔订单的滚动均价”
SELECT
    user_id,
    order_date,
    amount,
    SUM(amount) OVER (
        PARTITION BY user_id
        ORDER BY order_date ASC, order_id ASC
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cumulative_amount,
    ROUND(AVG(amount) OVER (
        PARTITION BY user_id
        ORDER BY order_date ASC, order_id ASC
        ROWS BETWEEN 1 PRECEDING AND CURRENT ROW
    ), 2) AS rolling_2_avg
FROM orders
WHERE status = 'paid';
```

常用窗口帧（Frame）写法：
- `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`：从本组第一行到当前行（累计求和）
- `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW`：前 6 行 + 当前行 = **近 7 条滚动窗口**

---

## 第 3 课：大厂高频 5 大业务场景模型（直接背套路，举一反三）

下面 5 道题覆盖了字节、美团、腾讯、阿里、拼多多等公司 DA/DE 实习笔面试 **80% 的 SQL 大题**。

### 模型 1：连续登录 N 天 / 最大连续登录天数（经典中的经典）

**数据表**：`user_logins(user_id, login_date)`（注意：同一用户一天可能登录多次！）。

**神级破题思路（“日期减序号 = 锚点日期”）**：
先对 `(user_id, login_date)` **去重**，再按日期升序编上 `rn = 1, 2, 3, ...`。观察下面的神奇规律：

| login_date | rn | `login_date - rn 天`（分组锚点 `grp`） |
| :--- | :--- | :--- |
| 2026-03-01 | 1 | `2026-02-28` |
| 2026-03-02 | 2 | `2026-02-28`（相同！） |
| 2026-03-03 | 3 | `2026-02-28`（相同！） |
| 2026-03-06 | 4 | `2026-03-02`（断开了，锚点变了！） |
| 2026-03-07 | 5 | `2026-03-02`（相同！） |

**只要日期是连续的，`日期` 和 `rn` 每天同时 `+1`，两者之差就恒定不变！** 按 `(user_id, grp)` 分组 `COUNT(*)` 就是每一段连续登录的天数！

```sql
WITH distinct_logins AS (
    -- 第 1 步：⚠️ 必须去重，否则一天登 2 次会破坏连续性！
    SELECT DISTINCT user_id, login_date
    FROM user_logins
),
numbered AS (
    -- 第 2 步：构造“锚点日期”（SQLite 写法；MySQL 用 DATE_SUB(login_date, INTERVAL rn DAY)）
    SELECT
        user_id,
        login_date,
        DATE(login_date, '-' || ROW_NUMBER() OVER (
            PARTITION BY user_id ORDER BY login_date
        ) || ' day') AS grp_anchor
    FROM distinct_logins
),
streaks AS (
    -- 第 3 步：统计每段连续登录的天数
    SELECT
        user_id,
        MIN(login_date) AS start_date,
        MAX(login_date) AS end_date,
        COUNT(*)        AS streak_days
    FROM numbered
    GROUP BY user_id, grp_anchor
)
-- 第 4 步：找出连续登录 >= 3 天的用户（或求每个用户的 MAX(streak_days)）
SELECT user_id, MAX(streak_days) AS max_consecutive_days
FROM streaks
GROUP BY user_id
HAVING MAX(streak_days) >= 3;
```

---

### 模型 2：次日留存率 / 7 日留存率

**定义**：某天首次登录（或注册）的新用户中，有多少比例在**第 +1 天（次日）**依然登录了？

**标准两步法**：
1. 算出每个用户的“首登日” `first_date = MIN(login_date)`；
2. 将“首登日表” `LEFT JOIN` 回“去重登录表”，条件为 `用户相同 AND 登录日 = 首登日 + 1 天`，最后用 `COUNT(次日用户) / COUNT(首日用户)`！

```sql
WITH distinct_logins AS (
    SELECT DISTINCT user_id, login_date
    FROM user_logins
),
first_login AS (
    SELECT user_id, MIN(login_date) AS first_date
    FROM distinct_logins
    GROUP BY user_id
)
SELECT
    f.first_date,
    COUNT(f.user_id) AS new_users,
    COUNT(d1.user_id) AS retained_d1_users,
    ROUND(1.0 * COUNT(d1.user_id) / COUNT(f.user_id), 4) AS d1_retention_rate
FROM first_login AS f
LEFT JOIN distinct_logins AS d1
    ON f.user_id = d1.user_id
   AND d1.login_date = DATE(f.first_date, '+1 day')
GROUP BY f.first_date
ORDER BY f.first_date;
```

*(⚠️ 面试小细节：乘 `1.0` 是为了避免某些数据库整数除法把 `1 / 2` 截断成 `0`！)*

---

### 模型 3：直播间最大同时在线人数（区间重叠 / 扫描线思维！）

还记得之前你说没学过“扫描线”吗？现在用 30 秒彻底秒懂它！

**题目**：给定 `live_room_logs(user_id, enter_time, leave_time)`，记录每个用户进入和离开直播间的时间，求**历史最大同时在线人数**。

**大白话拆解**：
不要去硬算两个时间段有没有重叠，把每条记录拆成**两个独立事件**：
- `enter_time` 时刻：在线人数 **`+1`**
- `leave_time` 时刻：在线人数 **`-1`**

然后把所有事件按时间从小到大排好队，一路累加（前缀和）——**累加过程中的最大值，就是最大同时在线人数！**（这就是“扫描线”的全部秘密，在第三篇 Python 算法里你会看到一模一样的思想！）

```sql
WITH events AS (
    -- 进入事件：+1
    SELECT enter_time AS event_time, 1 AS delta
    FROM live_room_logs
    UNION ALL
    -- 离开事件：-1
    SELECT leave_time AS event_time, -1 AS delta
    FROM live_room_logs
),
running_online AS (
    -- 按时间排序累加；若同一时刻有人进有人出，按 delta DESC（先算进再算出，视题目边界要求可调整）
    SELECT
        event_time,
        SUM(delta) OVER (
            ORDER BY event_time ASC, delta DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS online_cnt
    FROM events
)
SELECT MAX(online_cnt) AS peak_online_users
FROM running_online;
```

---

### 模型 4：会话切分（Sessionization）

**题目**：如果用户相邻两次操作间隔 **超过 30 分钟**，就认为开启了一次新的访问会话（Session），请给每条日志编上 `session_id`。

**核心 3 步套路**：
1. `LAG()` 拿到上一条操作时间，算出时间差；
2. 超过 30 分钟（或首条记录）标记 `is_new_session = 1`，否则标记 `0`；
3. 对 `is_new_session` 做**窗口累计求和 `SUM(...) OVER (...)`**——每遇到一个 `1`，会话编号自动加 1！

---

### 模型 5：SQL 面试必背 4 大避坑清单

1. **`NOT IN` 遇 `NULL` 变空集**：`x NOT IN (1, 2, NULL)` 永远返回空！改用 `LEFT JOIN ... WHERE b.id IS NULL` 或 `NOT EXISTS`。
2. **`LEFT JOIN` 过滤右表写进 `WHERE`**：会导致左表没匹配上的行被过滤掉（应放在 `ON` 里）。
3. **整数除法截断**：PostgreSQL 和 SQLite 里 `3 / 4 = 0`，算比率务必写 `1.0 * a / b` 或 `CAST(a AS FLOAT) / b`。
4. **分母为 0 报错**：用 `NULLIF(分母, 0)` 防止除零崩溃（如 `a / NULLIF(b, 0)`）。

---

## 第 4 课：底层原理、性能调优与数仓入门（面试加分项）

这一部分在实习面试里大多以**口头问答**出现，理解核心原理就能碾压大多数同龄竞争者。

### 4.1 为什么加了“索引”查询会快 100 倍？

把数据库表想象成一本 1000 页的厚书：
- **没有索引（全表扫描 Full Table Scan）**：找“窗口函数”三个字，只能从第 1 页翻到第 1000 页，`O(N)`。
- **B+Tree 索引**：就像书前面的**目录**（按序排列的多叉平衡树，高度通常只有 3–4 层），只需 3 次磁盘 I/O 就能精准定位页码，`O(log N)`。

#### 必须记住的 4 个高频索引考点
1. **最左前缀原则**：建了联合索引 `(user_id, order_date)`：
   - `WHERE user_id = 'U01'` ✅ 命中索引
   - `WHERE user_id = 'U01' AND order_date >= '2026-03-01'` ✅ 命中索引
   - `WHERE order_date >= '2026-03-01'` ❌ **跳过最左列，索引失效！**
2. **覆盖索引（Covering Index）**：如果你要查的列全都在索引里（无需再回到主表查整行数据，省去“回表”），速度极快。
3. **常见索引失效场景**：
   - 对索引列做函数/运算：`WHERE YEAR(order_date) = 2026` ❌ → 改成范围查询 `WHERE order_date >= '2026-01-01' AND order_date < '2027-01-01'` ✅
   - 模糊查询左通配符：`WHERE user_name LIKE '%明'` ❌ → 只有 `'小%'` 才能走索引。
   - 隐式类型转换：字符串列 `user_id` 拿数字去查 `WHERE user_id = 101` ❌。
4. **`EXPLAIN` 执行计划**：在任何 SQL 前面加 `EXPLAIN`（SQLite 中为 `EXPLAIN QUERY PLAN`），就能看到数据库到底走了 `SCAN`（全表扫描，危险）还是 `SEARCH USING INDEX`（索引查找，健康）。

### 4.2 数据仓库分层（DE 必考，DA 常问）

大厂不会把所有报表直接查业务库，通常会按 **4 层架构** 加工数据（你在简历项目里直接用这套分层，面试官会眼前一亮）：

```text
ODS（操作数据层）  -->  原样同步业务库原始表（保留脏数据，方便溯源）
 ↓  清洗、去重、补空值、统一口径
DWD（明细数据层）  -->  干净规范的明细事实表（如：已清洗的有效订单明细表）
 ↓  按主题轻度汇总（用户维、商品维、日维）
DWS（汇总数据层）  -->  可复用的宽表（如：用户每日消费汇总表、类目日销表）
 ↓  面向最终看板/业务需求
ADS（应用数据层）  -->  直接给 BI 报表看的最终指标（如：月度留存矩阵、RFM 分层表）
```

> **下一步**：SQL 两条主线已经完整打通！接下来打开 **[第三篇：Python 算法设计从基础到面试高频](03_python_algorithms.md)**，用你已有的 Python/链表/排序基础，一步步升级出系统化的算法设计能力！
