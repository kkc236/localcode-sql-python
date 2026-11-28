# 第三篇：Python 算法设计从基础到面试高频

> **本篇起点**：你已经了解 Python 基础语法、链表与基础排序。
> **本篇目标**：不需要刷 500 道题！你只需要掌握 **8 大核心算法设计模式（模板）**，就能解决 DA / DE 甚至大部分后端实习笔面试中 **90% 的高频算法题**。
> **阅读建议**：每一章都按「识别信号 → 核心思想 → 通用模板 → 经典实战 → 对应练习」组织。配套可运行练习与自动测试脚本位于 `practice/algo_exercises.py` 和 `practice/algo_solutions.py`。

---

## 第 0 章：算法设计的“仪表盘”——复杂度与 Python 容器代价

学算法设计的第一步，不是背代码，而是学会判断**“我的办法够不够快？”**

### 1. 常见时间复杂度体感（当数据量 `n = 100,000` 时）

| 复杂度 | 直观例子 | 面试评价 |
| :--- | :--- | :--- |
| `O(1)` | 查字典 `d[key]`、数组下标取值 `a[i]` | 瞬时完成（最优） |
| `O(log n)` | 二分查找（10 万条数据只需查 ~17 次！） | 极快 |
| `O(n)` | 扫一遍数组 / 链表 | 非常优秀（常是优化目标） |
| `O(n log n)` | Python 内置 `sort()` / 归并排序 / 堆排序 | 排序的标准代价 |
| `O(n^2)` | 双层嵌套 `for` 循环 | `n > 10,000` 就会超时，**通常需要优化！** |

### 2. Python 常用内置容器操作复杂度（写算法必背）

| 容器 | 查某元素是否存在 (`x in c`) | 末尾增删 | 头部增删 | 适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| `list` | `O(n)`（慢！） | `O(1)` | `O(n)`（慢！） | 按下标存序列、当栈用 |
| `dict` / `set` | **`O(1)`（极快！）** | `O(1)` | — | **降维提速的核心武器** |
| `collections.deque` | `O(n)` | `O(1)` | **`O(1)`** | 队列、BFS 层序搜索 |
| `heapq`（小根堆） | `O(n)` | 进出堆 `O(log n)` | 查最小值 `O(1)` | Top-K、动态最值 |

> **一句顶一万句**：在 Python 里，如果你在循环里写 `if x in my_list:`，整体复杂度立刻从 `O(n)` 恶化成 `O(n^2)`！把 `my_list` 换成 `set` 或 `dict`，瞬间快几千倍。

---

## 第 1 章：哈希表降维（把 `O(n^2)` 压成 `O(n)`）

### 什么时候用？
看到**“找两个数配对”、“统计出现次数”、“判断是否存在重复”、“快速查找历史记录”**，第一反应就是哈希表（`dict` / `set` / `collections.Counter`）。

### 核心思想：“用空间换时间”
暴力解法需要两层循环（一边走，一边回头找）。哈希表让你**一边往前走，一边把见过的元素记在小本本（`dict`）里**，下一次只需 `O(1)` 查本子，不用回头！

### 经典例题 1：两数之和（Two Sum）
给列表 `nums` 和 `target`，返回和为 `target` 的两个数的下标。

```python
def two_sum(nums: list[int], target: int) -> list[int]:
    seen = {}  # 小本本：{数值: 下标}
    for i, x in enumerate(nums):
        need = target - x
        if need in seen:          # O(1) 查本子：我需要的另一半出现过吗？
            return [seen[need], i]
        seen[x] = i               # 没找到，把自己记进本子
    return []
```
- **时间复杂度**：`O(n)`（只遍历一次）｜**空间复杂度**：`O(n)`。

### 经典例题 2：前缀和 + 哈希表（和为 K 的子数组个数）
> 🔗 **SQL 联动**：这就对应 SQL 里的累计求和 `SUM(x) OVER (ORDER BY ...)`！

如果把数组前 `i` 个数的累加和记作 `pre[i]`，那么区间 `(j, i]` 的和等于 `pre[i] - pre[j]`。
要让 `pre[i] - pre[j] == k`，等价于找之前出现过多少次 `pre[j] == pre[i] - k`！

```python
from collections import defaultdict

def subarray_sum(nums: list[int], k: int) -> int:
    count_map = defaultdict(int)
    count_map[0] = 1  # 空前缀和为 0，出现 1 次（非常关键！）
    prefix = 0
    ans = 0
    for x in nums:
        prefix += x
        ans += count_map[prefix - k]
        count_map[prefix] += 1
    return ans
```

---

## 第 2 章：双指针与滑动窗口（有序数组 & 连续子串杀手）

### 2.1 双指针（对撞指针 + 快慢指针）

- **对撞指针**（`left = 0, right = n - 1` 往中间靠）：适合**排好序的数组**找配对（如两数之和有序版、三数之和、验证回文）。
- **快慢指针**（`slow, fast` 同向出发）：适合**原地去重、移动零、链表找中点/判环**（你学过链表，链表判环就是 `fast` 每次走 2 步、`slow` 走 1 步，有环必相遇！）。

### 2.2 滑动窗口（解决“最长/最短连续子串或子数组”）

> 🔗 **SQL 联动**：类似 SQL 的滚动窗口 `ROWS BETWEEN ... AND CURRENT ROW`，区别是这里的窗口长度可以动态伸缩！

**核心思想**：把窗口 `[left, right]` 想象成一条毛毛虫：
1. **右指针 `right` 向前伸**：不断吃进新元素，更新窗口状态；
2. **一旦不满足条件（或满足缩短条件），左指针 `left` 往前缩**：吐出旧元素，直到重新合法；
3. **在合法时刻更新答案**。

#### 万能模板实战：无重复字符的最长子串
```python
def length_of_longest_substring(s: str) -> int:
    window = set()
    left = 0
    best = 0
    for right, ch in enumerate(s):
        # 只要当前字符在窗口里重复了，就不断收缩左边界
        while ch in window:
            window.remove(s[left])
            left += 1
        window.add(ch)
        best = max(best, right - left + 1)
    return best
```
- 虽然代码里有 `for` 套 `while`，但 `left` 和 `right` 各自最多只从头走到尾 1 次，所以总时间复杂度是 **`O(n)`**！

---

## 第 3 章：栈、单调栈与堆（Top-K 核心武器）

### 3.1 普通栈：处理“对称匹配”
Python 里直接用 `list` 的 `.append()` 和 `.pop()` 就是栈（后进先出 LIFO）。经典题：**有效括号匹配**（遇到左括号压栈，遇到右括号弹出栈顶看是否配对）。

### 3.2 单调栈：专治“找左边/右边第一个比我大（或小）的元素”

**大白话理解**：排队看电影，个子高的人一进来，前面比他矮的人全都被挡住了（以后再也不可能成为“右边第一个更高的人”），直接让他们出栈！栈里始终保持身高**单调递减**。

#### 经典例题：每日温度（问每一天要等几天才能遇到更暖和的一天）
```python
def daily_temperatures(temperatures: list[int]) -> list[int]:
    n = len(temperatures)
    ans = [0] * n
    stack = []  # 存“还没等到升温的日期下标”，对应温度单调递减

    for i, temp in enumerate(temperatures):
        # 今天比栈顶那天更暖和 -> 栈顶那天终于等到了！
        while stack and temp > temperatures[stack[-1]]:
            prev_day = stack.pop()
            ans[prev_day] = i - prev_day
        stack.append(i)
    return ans
```
- 每个下标最多入栈 1 次、出栈 1 次，总时间复杂度 **`O(n)`**！

### 3.3 堆 / 优先队列 `heapq`（大数据 Top-K 必考）

> 🔗 **SQL 联动**：在 SQL 里我们用 `ROW_NUMBER() ... WHERE rn <= K` 找 Top-K；在 Python 面对海量数据流时，直接全排序是 `O(n log n)`，用**大小为 `K` 的小根堆**只需要 **`O(n log K)`**！

**经典例题：求数组里第 `K` 大的元素**
维护一个容量只有 `K` 的小根堆（堆顶永远是当前前 `K` 名里最小的“守门员”）：新来的数只要比守门员大，就把守门员踢出去、换自己进来！扫完后堆顶就是第 `K` 大。

```python
import heapq

def find_kth_largest(nums: list[int], k: int) -> int:
    min_heap = []
    for x in nums:
        heapq.heappush(min_heap, x)
        if len(min_heap) > k:
            heapq.heappop(min_heap)  # 踢掉最小的，只留最大的 k 个
    return min_heap[0]
```
*(小贴士：Python 的 `heapq` 默认只有小根堆；如果需要大根堆，把数字取负号 `-x` 放进去即可！)*

---

## 第 4 章：二分查找（不再写错边界的万能模板）

你学过基础排序，而**“有序”或“单调性”**就是二分查找的最大信号——每次排除一半，复杂度 `O(log n)`。

很多人写二分容易死循环或差 1 位，**记住这一套统一闭区间模板 `[left, right]` 就能通吃**：

```python
def lower_bound(nums: list[int], target: int) -> int:
    """返回有序数组中第一个 >= target 的元素下标（若全小于则返回 len(nums)）"""
    left, right = 0, len(nums) - 1
    while left <= right:             # 闭区间条件永远是 <=
        mid = (left + right) // 2
        if nums[mid] >= target:
            right = mid - 1          # 答案可能是 mid 或在左边，继续往左逼近
        else:
            left = mid + 1           # mid 太小了，答案一定在右边
    return left
```

**妙用**：
- 找精确目标：`idx = lower_bound(nums, target)`，判断 `idx < len(nums) and nums[idx] == target`。
- 找第一个 `> target`（即右边界 + 1）：直接调用 `lower_bound(nums, target + 1)`！

---

## 第 5 章：递归、二叉树与图搜索（DFS / BFS / 拓扑排序）

### 5.1 递归的 3 步写法（别去人肉展开几十层调用栈！）
写任何树或递归函数，只盯住 3 件事：
1. **函数定义**：明确它接收什么、返回什么（例如 `max_depth(node)` 返回以 `node` 为根的子树最大深度）；
2. **终止条件（Base Case）**：`if not node: return 0`；
3. **本层怎么合并子问题**：`return 1 + max(max_depth(node.left), max_depth(node.right))`。

### 5.2 图搜索双剑客：DFS（深度优先）与 BFS（广度优先）
- **DFS（一条路走到黑，碰壁再回头）**：用递归或栈，适合**连通块计数（如“岛屿数量”）、路径遍历**。
- **BFS（像水波一圈一圈往外扩）**：用 `collections.deque` 队列，**天生求无权图的“最短步数”**！

### 5.3 拓扑排序（数据开发面试隐藏彩蛋！）
> 🔗 **数仓联动**：公司里每天凌晨要跑 500 张 SQL 表（`ODS → DWD → DWS → ADS`），表 B 依赖表 A 跑完才能跑。**调度系统怎么排定执行顺序、怎么发现循环依赖？用的就是拓扑排序！**

**核心步骤（Kahn 算法，极其直观）**：
1. 统计每个节点的“前置依赖数量”（**入度 `indegree`**）；
2. 把所有入度为 `0`（没有任何前置依赖）的节点放进队列；
3. 每次弹出一个节点加入结果，并把依赖它的后续节点入度 `-1`；如果某个后续节点入度降为 `0`，就把它也放进队列；
4. 最后如果排出来的节点数等于总节点数，说明无环可调度；否则存在死循环！

```python
from collections import deque, defaultdict

def topo_sort(num_tasks: int, dependencies: list[tuple[int, int]]) -> list[int]:
    """dependencies 中的 (a, b) 表示必须先完成 a，再做 b。返回合法执行顺序；有环返回空列表。"""
    graph = defaultdict(list)
    indegree = [0] * num_tasks
    for pre, nxt in dependencies:
        graph[pre].append(nxt)
        indegree[nxt] += 1

    queue = deque(i for i in range(num_tasks) if indegree[i] == 0)
    order = []
    while queue:
        cur = queue.popleft()
        order.append(cur)
        for nxt in graph[cur]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)

    return order if len(order) == num_tasks else []
```

---

## 第 6 章：从零彻底听懂「贪心」与「扫描线」（其实超级简单！）

你之前提到还没学过贪心和扫描线，其实它们都是建立在你**已经掌握的「排序」**之上的！

### 6.1 什么是贪心算法（Greedy）？
**大白话**：每一步都只挑**当下看起来最划算的选择**，不回头反悔，最终正好凑出全局最优解。
> 举个生活例子：收银员找零钱 65 元，钞票面额是 50、20、10、5、1。你根本不需要列出所有组合，直接**每次挑能用的最大面额**（50 + 10 + 5）就完了——这就是贪心！

#### 经典入门题：合并重叠区间（Merge Intervals）
给定若干时间段 `[[1, 3], [2, 6], [8, 10], [15, 18]]`，把重叠的区间合并成 `[[1, 6], [8, 10], [15, 18]]`。

**只需两步**：
1. **先按左端点排序**（你已经会排序了！排完序，可能重叠的区间就自然紧挨在一起了）；
2. 从左往右扫：如果当前区间的起点 `<=` 上一个合并区间的终点，说明重叠了，把终点拉长到 `max(旧终点, 新终点)`；否则直接作为新区间加入答案！

```python
def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    if not intervals:
        return []
    intervals.sort(key=lambda x: x[0])  # 第 1 步：按左端点排序
    merged = [intervals[0]]
    for start, end in intervals[1:]:
        if start <= merged[-1][1]:      # 有重叠：拉长右边界
            merged[-1][1] = max(merged[-1][1], end)
        else:                           # 无重叠：开启新区间
            merged.append([start, end])
    return merged
```

### 6.2 什么是扫描线（Sweep Line）？
> 🔗 **SQL 联动**：这就是第二篇里「直播间最大同时在线人数」的 Python 亲兄弟！

**题目**：给定一批会议时间 `[[0, 30], [5, 10], [15, 20]]`，问最多同时需要几间会议室（即最大同时重叠区间数）？

**大白话拆解（3 步秒杀）**：
1. 把每个会议 `[start, end]` 拆成两个事件：`(start, +1)` 表示占用 1 间，`(end, -1)` 表示释放 1 间；
2. 把所有事件按时间从小到大排序（同一时刻先释放 `-1` 再占用 `+1`，因为前一场刚结束下一场就能接着用）；
3. 一路累加，记录历史最大值！

```python
def min_meeting_rooms(intervals: list[list[int]]) -> int:
    events = []
    for start, end in intervals:
        events.append((start, 1))
        events.append((end, -1))
    events.sort(key=lambda x: (x[0], x[1]))  # 时间升序，同时间 -1 在 +1 前

    cur = 0
    peak = 0
    for _, delta in events:
        cur += delta
        peak = max(peak, cur)
    return peak
```

你看，“扫描线”听起来高大上，核心代码不到 10 行，用的就是**排序 + 累加**！

---

## 第 7 章：从零彻底听懂「动态规划（DP）」五步法

不要被“动态规划”四个字吓到，它的本质只有一句话：
**把大问题拆成小问题，用一个表格（数组 `dp`）把小问题的答案存下来，避免重复计算，一步步推到大问题。**

### 通用五步法（每道 DP 题都按这个流程走）
1. **定义状态**：明确 `dp[i]` 代表什么含义（最重要的一步！）；
2. **找状态转移方程**：`dp[i]` 怎么由前面的 `dp[i-1]`、`dp[i-2]` 算出来；
3. **初始化起点**：`dp[0]`、`dp[1]` 是多少；
4. **确定遍历顺序**：通常是从小到大 `for i in range(...)`；
5. **返回最终答案**（一般是 `dp[-1]` 或 `max(dp)`）。

### 入门例题 1：爬楼梯（最直观的 DP）
每次能爬 1 阶或 2 阶，爬到第 `n` 阶有多少种方法？
- **定义**：`dp[i]` = 爬到第 `i` 阶的方法数。
- **转移**：要踩上第 `i` 阶，最后一步要么从 `i-1` 跨 1 步，要么从 `i-2` 跨 2 步 → `dp[i] = dp[i-1] + dp[i-2]`。
- **初始化**：`dp[1] = 1, dp[2] = 2`。

```python
def climb_stairs(n: int) -> int:
    if n <= 2:
        return n
    a, b = 1, 2  # 只存前两步即可，空间复杂度压到 O(1)！
    for _ in range(3, n + 1):
        a, b = b, a + b
    return b
```

### 入门例题 2：最大子数组和（Kadane 算法，面试超高频）
给定整数数组 `nums`（含负数），找一个连续子数组使其和最大，返回最大和。
- **定义**：`dp[i]` = **必须以 `nums[i]` 结尾**的最大连续子数组和。
- **转移**：走到 `nums[i]` 时只有两个选择——① 接着前面继续加（`dp[i-1] + nums[i]`），② 前面拖后腿了，从自己重新开始（`nums[i]`）→ `dp[i] = max(nums[i], dp[i-1] + nums[i])`。

```python
def max_subarray(nums: list[int]) -> int:
    cur_max = nums[0]
    global_max = nums[0]
    for x in nums[1:]:
        cur_max = max(x, cur_max + x)
        global_max = max(global_max, cur_max)
    return global_max
```

### 进阶高频题：零钱兑换（完全背包入门）
给定硬币面额 `coins = [1, 2, 5]` 和总金额 `amount = 11`，求凑出总金额所需的**最少硬币枚数**（凑不出返回 `-1`）。
- **定义**：`dp[x]` = 凑出金额 `x` 需要的最少硬币数。
- **转移**：最后一枚如果选了面额 `c`，那之前必须凑出 `x - c`，所以 `dp[x] = min(dp[x], dp[x - c] + 1)`。

```python
def coin_change(coins: list[int], amount: int) -> int:
    dp = [float('inf')] * (amount + 1)
    dp[0] = 0
    for x in range(1, amount + 1):
        for c in coins:
            if x >= c:
                dp[x] = min(dp[x], dp[x - c] + 1)
    return dp[amount] if dp[amount] != float('inf') else -1
```

---

## 本篇通关练习清单

打开配套的 **`practice/algo_exercises.py`**，里面已经为你准备好了覆盖上面每一章的 **12 道核心练习题 + 自动测试用例**！你可以直接在本地逐题填空、运行测试，卡壳时再对照 `practice/algo_solutions.py` 的逐行注释核对。
