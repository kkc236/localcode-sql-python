# 第一篇：SQL 零基础核心语法全通关

> **本篇目标**：完全从零起步，不靠死记硬背，让你看到任何业务数据表，都能自己顺畅写出**查、筛、排、分组聚合、多表关联、条件分支与子查询**。
>
> **方言说明**：你之前接触过 `PostgreSQL`（常简称 PG），而互联网实习中最常见的是 `MySQL`、`PostgreSQL`、`Hive/Spark SQL` 和本地练手用的 `SQLite`。**90% 以上的基础语法完全一致**；少数有差异的地方（如日期加减、字符串拼接），我会在文末特别标注。

---

## 0. 先建立直觉：数据库和表到底是什么？

在写第一行代码前，只需要记住一个最准确的比喻：

- **数据库（Database）** = 一整个 Excel 工作簿文件（比如 `shop.db`）
- **数据表（Table）** = 工作簿里的一个个 Sheet 页（比如 `users` 用户表、`orders` 订单表）
- **行（Row / Record）** = 一条具体记录（比如“订单 101”）
- **列（Column / Field）** = 一个属性字段（比如 `amount` 金额、`order_date` 日期）
- **SQL（Structured Query Language）** = 你用来向数据库“提问”的极简英语指令

在本篇教程里，我们统一使用两张迷你电商表来演练（这些数据也已经预置在配套的 `practice/shop.db` 中，随时可以运行验证）：

### `users`（用户表）

| user_id | user_name | city | register_date |
| :--- | :--- | :--- | :--- |
| U01 | 小明 | 上海 | 2026-01-10 |
| U02 | 小红 | 北京 | 2026-01-12 |
| U03 | 小刚 | 上海 | 2026-02-01 |
| U04 | 小丽 | 深圳 | 2026-02-15 |
| U05 | 小华 | 北京 | 2026-03-01 |

### `orders`（订单表）

| order_id | user_id | category | amount | status | order_date |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 101 | U01 | 数码 | 800 | paid | 2026-02-15 |
| 102 | U02 | 服饰 | 350 | paid | 2026-03-05 |
| 103 | U01 | 服饰 | 220 | paid | 2026-03-10 |
| 104 | U03 | 食品 | 120 | cancelled | 2026-03-12 |
| 105 | U02 | 数码 | 1500 | paid | 2026-03-18 |
| 106 | U01 | 食品 | 60 | paid | 2026-03-20 |
| 107 | U04 | 服饰 | 480 | paid | 2026-03-25 |
| 108 | U03 | 数码 | 990 | paid | 2026-04-02 |

*(注意：用户 `U05` 小华注册了但**还没有下过单**，这个细节会在第 3 课讲 `LEFT JOIN` 时派上大用场！)*

---

## 第 1 课：单表查询核心四件套（查、筛、排、截）

写 SQL 就像搭积木，单表查询最常用的只有 **4 块积木**，并且**书写顺序固定**：

```sql
SELECT   要看哪些列           -- 1. 选列（* 代表全部列）
FROM     哪张表               -- 2. 指定表
WHERE    满足什么条件         -- 3. 筛选行（可选）
ORDER BY 按哪列排序           -- 4. 排序（ASC 升序 / DESC 降序，可选）
LIMIT    只看前几条;          -- 5. 截断条数（可选）
```

### 1.1 `SELECT` 与 `FROM`：选出你关心的列

```sql
-- 查出所有订单的订单号、用户和金额，并给 amount 起一个中文别名
SELECT order_id, user_id, amount AS 订单金额
FROM orders;
```

- `*` 表示“所有列”，学习调试时方便，但在**实习正式写 SQL 时尽量写明具体列名**（避免表字段一多就查出一堆无用数据）。
- `AS` 用来给列或计算结果起别名（`AS` 关键字本身可以省略，但写出来更清晰）。
- 去重使用 `SELECT DISTINCT`：

```sql
-- 查出订单表里出现过哪些不同的商品类目
SELECT DISTINCT category
FROM orders;
```

结果：`数码`、`服饰`、`食品`。

### 1.2 `WHERE`：按条件筛选行（最核心的过滤器）

记住 **3 条铁律**：
1. **字符串和日期必须用单引号** `'...'`（如 `'paid'`、`'2026-03-01'`）；数字不要加引号。
2. 等于是**单个** `=`（不像 Python 的 `==`）；不等于推荐写 `<>` 或 `!=`。
3. 判空必须用 `IS NULL` / `IS NOT NULL`，**绝对不能写 `= NULL`**！

常用条件运算符速查：

| 运算符 | 含义 | 示例 |
| :--- | :--- | :--- |
| `=`, `<>`, `>`, `>=`, `<`, `<=` | 常规比较 | `amount >= 300` |
| `AND` / `OR` / `NOT` | 逻辑组合（混用时**一定加括号**！） | `status = 'paid' AND amount > 200` |
| `BETWEEN a AND b` | 闭区间 `[a, b]`（含两端） | `amount BETWEEN 100 AND 500` |
| `IN (...)` | 属于集合中任意一个 | `category IN ('数码', '服饰')` |
| `LIKE` | 模糊匹配（`%` 任意多字符，`_` 单个字符） | `user_name LIKE '小%'` |
| `IS NULL` / `IS NOT NULL` | 是否为空值 | `city IS NOT NULL` |

**示例**：找出 2026 年 3 月以后（含 3 月 1 日）、已支付（`paid`）且金额不低于 300 的订单，按金额从高到低排，只看前 3 条：

```sql
SELECT order_id, user_id, category, amount, order_date
FROM orders
WHERE status = 'paid'
  AND order_date >= '2026-03-01'
  AND amount >= 300
ORDER BY amount DESC
LIMIT 3;
```

**输出结果**：

| order_id | user_id | category | amount | order_date |
| :--- | :--- | :--- | :--- | :--- |
| 105 | U02 | 数码 | 1500 | 2026-03-18 |
| 108 | U03 | 数码 | 990 | 2026-04-02 |
| 107 | U04 | 服饰 | 480 | 2026-03-25 |

### 1.3 `ORDER BY` 多字段排序

可以按多个字段依次排序：比如先按 `category` 升序，同类目里再按 `amount` 降序：

```sql
SELECT order_id, category, amount
FROM orders
ORDER BY category ASC, amount DESC;
```

> **脑内执行顺序（非常重要！）**
> 你写的是 `SELECT → FROM → WHERE → ORDER BY → LIMIT`，
> 但数据库**真正执行**的顺序是：**`FROM`（找表）→ `WHERE`（筛行）→ `SELECT`（挑列/算别名）→ `ORDER BY`（排序）→ `LIMIT`（截断）**。
> 这解释了一个新手高频报错：**为什么不能在 `WHERE` 里用 `SELECT` 定义的别名？** 因为执行 `WHERE` 时，`SELECT` 还没跑呢！

### ✍️ 第 1 课随堂练习

1. 从 `users` 表查出所有**上海**或**北京**的用户姓名和注册日期，按注册日期从早到晚排序。
2. 从 `orders` 表查出用户 `'U01'` 所有**已支付**的订单，按金额从高到低排，只取金额最高的那 1 笔。

<details>
<summary>点击查看参考答案</summary>

```sql
-- 练习 1
SELECT user_name, register_date
FROM users
WHERE city IN ('上海', '北京')
ORDER BY register_date ASC;

-- 练习 2
SELECT order_id, user_id, category, amount, order_date
FROM orders
WHERE user_id = 'U01'
  AND status = 'paid'
ORDER BY amount DESC
LIMIT 1;
```

</details>

---

## 第 2 课：聚合统计与分组（`GROUP BY` 与 `HAVING`）

业务上很少只看单条订单，老板和面试官更爱问：
- “一共卖了多少钱？”
- “每个用户下了几单、总消费多少？”
- “哪些用户的总消费超过了 1000 元？”

这就需要 **聚合函数 + `GROUP BY`**。

### 2.1 五大常用聚合函数

| 函数 | 含义 | 注意事项 |
| :--- | :--- | :--- |
| `COUNT(*)` | 统计总行数（含 `NULL`） | 最常用，数记录数 |
| `COUNT(col)` | 统计该列**非空**的行数 | 自动跳过 `NULL` |
| `COUNT(DISTINCT col)` | 统计该列**去重后**的非空个数 | 算“下单人数（UV）”必用！ |
| `SUM(col)` | 求和 | 自动忽略 `NULL` |
| `AVG(col)` | 平均值 | 分母是不含 `NULL` 的行数 |
| `MAX(col)` / `MIN(col)` | 最大值 / 最小值 | 数字、日期都能用 |

**整表汇总（不分组）**：统计所有已支付订单的订单数、下单人数（去重）、总金额、客单价（平均每单金额）：

```sql
SELECT
    COUNT(*)                AS 订单数,
    COUNT(DISTINCT user_id) AS 下单人数,
    SUM(amount)             AS 总成交额,
    ROUND(AVG(amount), 2)   AS 平均客单价
FROM orders
WHERE status = 'paid';
```

**输出结果**：

| 订单数 | 下单人数 | 总成交额 | 平均客单价 |
| :--- | :--- | :--- | :--- |
| 7 | 4 | 4400.0 | 628.57 |

### 2.2 `GROUP BY`：把表“按组折叠”

你可以把 `GROUP BY user_id` 想象成：**先把表按 `user_id` 拆成几叠小纸片，每一叠算一个汇总结果，最后每叠缩成 1 行。**

> **黄金法则**：用了 `GROUP BY` 之后，`SELECT` 里只能出现两类东西：
> 1. 出现在 `GROUP BY` 里的列（分组键）
> 2. 被聚合函数包起来的列（`SUM(...)`、`COUNT(...)` 等）

**示例**：统计每个用户在 `paid` 订单中的订单数与总消费额：

```sql
SELECT
    user_id,
    COUNT(*)    AS order_cnt,
    SUM(amount) AS total_amount
FROM orders
WHERE status = 'paid'
GROUP BY user_id
ORDER BY total_amount DESC;
```

**输出结果**：

| user_id | order_cnt | total_amount |
| :--- | :--- | :--- |
| U02 | 2 | 1850.0 |
| U01 | 3 | 1080.0 |
| U03 | 1 | 990.0 |
| U04 | 1 | 480.0 |

### 2.3 `WHERE` vs `HAVING`（面试高频概念题！）

如果我现在想**只保留总消费额 > 1000 的用户**，该写在哪？

- **`WHERE`**：在**分组之前**筛选原始行（因此 `WHERE` 里**不能**写 `SUM()`、`COUNT()` 等聚合函数）。
- **`HAVING`**：在**分组之后**筛选分组结果（专门用来过滤 `SUM()`、`COUNT()` 的条件）。

```sql
SELECT
    user_id,
    COUNT(*)    AS order_cnt,
    SUM(amount) AS total_amount
FROM orders
WHERE status = 'paid'            -- 先去掉取消单（行级过滤）
GROUP BY user_id                 -- 再按用户分组汇总
HAVING SUM(amount) > 1000        -- 最后只留总消费 > 1000 的组（组级过滤）
ORDER BY total_amount DESC;
```

**输出结果**：只有 `U02` (1850) 和 `U01` (1080)。

### ✍️ 第 2 课随堂练习

1. 统计 `orders` 表中**每个商品类目（`category`）**的已支付订单数、总销售额和最高单笔金额，按总销售额降序排列。
2. 找出已支付订单数 **大于等于 2 笔** 的用户 `user_id` 及其平均每单金额。

<details>
<summary>点击查看参考答案</summary>

```sql
-- 练习 1
SELECT
    category,
    COUNT(*)    AS order_cnt,
    SUM(amount) AS total_sales,
    MAX(amount) AS max_amount
FROM orders
WHERE status = 'paid'
GROUP BY category
ORDER BY total_sales DESC;

-- 练习 2
SELECT
    user_id,
    COUNT(*)              AS order_cnt,
    ROUND(AVG(amount), 2) AS avg_amount
FROM orders
WHERE status = 'paid'
GROUP BY user_id
HAVING COUNT(*) >= 2;
```

</details>

---

## 第 3 课：多表连接（`JOIN`）——把分散的信息拼起来

现实工作中，用户信息在 `users` 表，订单信息在 `orders` 表。如果我们想知道 **“每个城市的总成交额”**，单靠一张表查不出来，就必须通过它们共同的“桥梁字段”（`user_id`）把两张表连起来。

把 `JOIN` 想象成 Excel 里的 **`VLOOKUP`**，而且比 VLOOKUP 强十倍！

### 3.1 最常用的两种连接（占实习日常 95%）

1. **`INNER JOIN`（内连接）**：只保留**两边都能匹配上**的行（取交集）。
   - 没下过单的用户 `U05`（小华）**不会**出现在结果里。
2. **`LEFT JOIN`（左连接）**：**保留左表的全部行**，右表匹配得上就拼过来，匹配不上就填 `NULL`。
   - 如果左表是 `users`、右表是 `orders`，`U05` 依然会保留，他的订单字段显示为 `NULL`。

```text
INNER JOIN:  [左表] ∩ [右表]   （只留两边都有的）
LEFT JOIN:   [左表全部] + 匹配上的右表（没匹配上右表补 NULL）
```

### 3.2 实战对比：看懂 `INNER JOIN` 与 `LEFT JOIN` 的差别

**场景 A**：查询每笔已支付订单对应的**用户姓名**和**所在城市**（只看有订单的记录 → `INNER JOIN`）：

```sql
SELECT
    o.order_id,
    u.user_name,
    u.city,
    o.amount
FROM orders AS o
INNER JOIN users AS u
    ON o.user_id = u.user_id
WHERE o.status = 'paid';
```

*(给表起短别名 `o`、`u` 是行业标准写法，既省字又能避免同名列 `user_id` 歧义。)*

**场景 B**：查询**所有注册用户**的已支付订单数与总消费（没下过单的用户也要显示 `0`！→ 必须 `LEFT JOIN`）：

```sql
SELECT
    u.user_id,
    u.user_name,
    COUNT(o.order_id)               AS paid_cnt,
    COALESCE(SUM(o.amount), 0)      AS total_amount
FROM users AS u
LEFT JOIN orders AS o
    ON u.user_id = o.user_id
   AND o.status = 'paid'            -- ⚠️ 关键细节！看下方避坑说明
GROUP BY u.user_id, u.user_name
ORDER BY total_amount DESC;
```

**输出结果**：

| user_id | user_name | paid_cnt | total_amount |
| :--- | :--- | :--- | :--- |
| U02 | 小红 | 2 | 1850.0 |
| U01 | 小明 | 3 | 1080.0 |
| U03 | 小刚 | 1 | 990.0 |
| U04 | 小丽 | 1 | 480.0 |
| U05 | 小华 | 0 | 0.0 |

### ⚠️ 面试第一大坑：`LEFT JOIN` 时，右表条件放 `ON` 还是 `WHERE`？

这是实习面试被问烂的经典题！对比下面两段代码：

- **正确（放 `ON`）**：`ON u.user_id = o.user_id AND o.status = 'paid'`
  - 先只拿右表的 `paid` 订单去匹配左表；小华匹配不到，`LEFT JOIN` 仍然保留小华，右侧填 `NULL`。
- **错误（放 `WHERE`）**：`WHERE o.status = 'paid'`
  - 连表完成后，小华那行的 `o.status` 是 `NULL`，`WHERE o.status = 'paid'` 会直接把小华**过滤掉**！`LEFT JOIN` 瞬间退化成了 `INNER JOIN`！
- **另外两个细节**：
  1. 计数必须写 `COUNT(o.order_id)` 而不是 `COUNT(*)`！因为小华那行虽然右侧是 `NULL`，但整行存在，`COUNT(*)` 会错误地数成 `1`，而 `COUNT(o.order_id)` 会正确地数成 `0`。
  2. `COALESCE(x, 0)` 表示“如果 `x` 是 `NULL`，就替换成 `0`”（PostgreSQL / MySQL / SQLite 全通用）。

### 3.3 经典反查技巧：找出“从未下过单的用户”

利用 `LEFT JOIN` 没匹配上会补 `NULL` 的特性：

```sql
SELECT u.user_id, u.user_name
FROM users AS u
LEFT JOIN orders AS o
    ON u.user_id = o.user_id
WHERE o.order_id IS NULL;
```

结果：`U05 小华`。这比写 `NOT IN` 更安全（`NOT IN` 遇到 `NULL` 会返回空集！）。

### ✍️ 第 3 课随堂练习

1. 统计**每个城市**的已支付订单总金额，按总金额从高到低排列（输出 `city, total_amount`）。
2. 找出**所有用户**中，从未买过 `'数码'` 类商品（`status = 'paid'`）的用户姓名。

<details>
<summary>点击查看参考答案</summary>

```sql
-- 练习 1
SELECT
    u.city,
    SUM(o.amount) AS total_amount
FROM orders AS o
INNER JOIN users AS u
    ON o.user_id = u.user_id
WHERE o.status = 'paid'
GROUP BY u.city
ORDER BY total_amount DESC;

-- 练习 2
SELECT u.user_id, u.user_name
FROM users AS u
LEFT JOIN orders AS o
    ON u.user_id = o.user_id
   AND o.category = '数码'
   AND o.status = 'paid'
WHERE o.order_id IS NULL;
```

</details>

---

## 第 4 课：条件分支（`CASE WHEN`）与子查询入门

### 4.1 `CASE WHEN`：SQL 里的 `if / elif / else`

在 Python 里你会写 `if amount >= 1000: ... elif amount >= 300: ... else: ...`。
在 SQL 里，对应的写法就是 `CASE WHEN ... THEN ... ELSE ... END`：

```sql
-- 给每笔订单打上金额等级标签
SELECT
    order_id,
    amount,
    CASE
        WHEN amount >= 1000 THEN '高额订单'
        WHEN amount >= 300  THEN '中额订单'
        ELSE '小额订单'
    END AS amount_level
FROM orders
WHERE status = 'paid';
```

#### 🔥 超级实用技能：条件聚合（`SUM(CASE WHEN ...)`）

如果想**在一行里同时算出**每个用户的“已支付订单数”和“已取消订单数”，用 `CASE WHEN` 套进 `SUM` 里就是标准答案：

```sql
SELECT
    user_id,
    SUM(CASE WHEN status = 'paid'      THEN 1 ELSE 0 END) AS paid_cnt,
    SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_cnt,
    SUM(CASE WHEN status = 'paid'      THEN amount ELSE 0 END) AS paid_amount
FROM orders
GROUP BY user_id;
```

这个技巧在数据分析里叫**条件聚合 / 行转列（透视表）**，几乎每天都会用到！

### 4.2 子查询（Subquery）：把一次查询的结果当成中间值

当你发现“一步算不出来，必须先算一个数，再拿这个数去筛选”时，就可以用子查询。

**例子**：找出金额**高于全表已支付订单平均金额**的所有已支付订单。

分两步想：
1. 先算全表已支付平均金额：`SELECT AVG(amount) FROM orders WHERE status = 'paid'`（结果约 `628.57`）。
2. 把第 1 步塞进 `WHERE` 里：

```sql
SELECT order_id, user_id, amount
FROM orders
WHERE status = 'paid'
  AND amount > (
      SELECT AVG(amount)
      FROM orders
      WHERE status = 'paid'
  );
```

> **预告**：如果嵌套两三层子查询，代码会变得像套娃一样难读。在**第二篇第 1 课**，我们会学 **`CTE（WITH 语句）`**，让你像写 Python 临时变量一样把多步 SQL 拆得清清楚楚！

---

## 附：PostgreSQL / MySQL / SQLite 常见小差异速查

你之前接触过 PostgreSQL，这里帮你整理 4 个最常见的小差异，免得换数据库时懵掉：

| 功能 | PostgreSQL | MySQL | SQLite（本教程沙盒） |
| :--- | :--- | :--- | :--- |
| 字符串拼接 | `'a' \|\| 'b'` 或 `CONCAT('a','b')` | `CONCAT('a','b')` | `'a' \|\| 'b'` |
| 截取年月 | `TO_CHAR(order_date, 'YYYY-MM')` | `DATE_FORMAT(order_date, '%Y-%m')` | `SUBSTR(order_date, 1, 7)` |
| 日期加 1 天 | `order_date + INTERVAL '1 day'` | `DATE_ADD(order_date, INTERVAL 1 DAY)` | `DATE(order_date, '+1 day')` |
| 两日期相差天数 | `(d2 - d1)`（日期型直接相减） | `DATEDIFF(d2, d1)` | `JULIANDAY(d2) - JULIANDAY(d1)` |

> **通关检验**：现在你可以打开 `practice/practice_sql.py`，亲手把上面所有例题和练习跑一遍！等你写第 1–4 课不卡壳后，立刻进入 **[第二篇：SQL 实习面试核心进阶](02_sql_advanced_interview.md)**！
