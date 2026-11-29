# LocalCode · 10 天 SQL & Python 算法沉浸式学习舱

> 一款**零第三方依赖、离线秒开、极简纸墨风**的本地 LeetCode 式学习与刷题软件，内置完整的 **10 天渐进式课程 PPT（75 页）**、**38 道实战自动判题练习（20 SQL + 18 Python）** 以及 **3 篇配套系统教程**，面向数据分析（DA）/ 数据开发（DE）实习准备。

![LocalCode 界面预览](assets/preview.png)

---

## 核心特性

- **零依赖开箱即用**：后端 100% 基于 Python 3 标准库（`http.server` + `sqlite3` + `subprocess`），前端纯原生 HTML/CSS/JS，无需 `npm` 或 `pip install`，克隆后一行命令即刻启动。
- **极致克制的沉浸式阅读与编码体验**：
  - 提供 **纸白 / 暖纸护眼 / 静谧暗夜** 三套低疲劳主题；
  - 实时 SQL / Python 语法高亮、精准单列行号、可拖拽分屏、`Ctrl+K` 全局搜题、`Ctrl+Enter` 秒级判题；
  - SQL 练习内置 **数据表交互预览**（点击列名直接插入代码）与零基础友好的 **积木辅助模式**。
- **App 内置 PPT 阅读 + 一键调用本机 PowerPoint**：
  - 全部 10 天课件已预渲染为高清幻灯片，在 App 内可直接用 `← / →` 沉浸翻阅，刷题时还能点「快速查阅本课 PPT」随时对照而不丢失代码；
  - 同时支持一键在本地 PowerPoint / 默认软件中打开原 `.pptx` 文件。
- **真实双引擎自动判题**：
  - **SQL 引擎**：隔离内存 SQLite 实时执行，左右并排输出对比并标红差异单元格，附带中文新手排错诊断（中文引号、别名顺序、排序不符等）；
  - **Python 引擎**：隔离子进程执行（3.5s 超时保护），支持逐用例输入/输出校验、`print()` 调试输出捕获与自定义校验器（拓扑排序、无序分组等）。
- **可扩展的「题目容器」**：所有题目存储在结构化 `problems.json` 中，支持在界面直接导入 JSON 新题或刷新热加载。

---

## 快速开始

环境要求：**Python 3.10+**（无需安装任何第三方依赖包）

```bash
git clone https://github.com/kkc236/localcode-sql-python.git
cd localcode-sql-python
python server.py
```

启动后会自动在浏览器打开 `http://127.0.0.1:18765`。

- **Windows 用户**：也可以直接双击目录内的 `双击启动_刷题软件.bat`（静默启动、自动探测空闲端口，并以独立应用窗口打开）。

---

## 10 天完整课程路线（内置 PPT + 38 道自动判题）

| 天数 | 课程主题 | 配套课件 | 实战练习 |
| :--- | :--- | :--- | :--- |
| **Day 01** | SQL 零基础起跑：单表查询四件套 | `slides/Day01_SQL零基础单表查询.pptx` (12 页) | 3 SQL |
| **Day 02** | SQL 聚合统计与分组 (`GROUP BY / HAVING`) + 复杂度直觉 | `slides/Day02_SQL分组聚合与复杂度.pptx` (7 页) | 3 SQL + 1 Python |
| **Day 03** | SQL 多表连接 (`INNER / LEFT JOIN`) + Python 哈希表降维 | `slides/Day03_SQL多表连接与哈希表.pptx` (7 页) | 2 SQL + 2 Python |
| **Day 04** | SQL 条件聚合 (`CASE WHEN`)、CTE + Python 前缀和 | `slides/Day04_SQL条件聚合CTE与前缀和.pptx` (7 页) | 2 SQL + 2 Python |
| **Day 05** | SQL 窗口函数（上）Top-N + Python 堆 (`heapq`) | `slides/Day05_SQL窗口TopN与Python堆.pptx` (7 页) | 2 SQL + 2 Python |
| **Day 06** | SQL 偏移/滚动窗口 (`LAG / ROWS BETWEEN`) + 双指针与滑窗 | `slides/Day06_SQL滚动窗口与滑窗双指针.pptx` (7 页) | 2 SQL + 2 Python |
| **Day 07** | SQL 连续登录与次日留存率 + Python 栈与单调栈 | `slides/Day07_SQL连登留存与单调栈.pptx` (7 页) | 2 SQL + 2 Python |
| **Day 08** | SQL 同时在线峰值 + 贪心、扫描线与二分模板 | `slides/Day08_SQL峰值与贪心扫描线二分.pptx` (7 页) | 1 SQL + 3 Python |
| **Day 09** | SQL 索引调优与数仓四层架构 + 网格 DFS 与 DAG 拓扑排序 | `slides/Day09_SQL调优数仓与图拓扑排序.pptx` (7 页) | 2 SQL + 2 Python |
| **Day 10** | 动态规划五步法 + RFM 用户分层压轴建模 | `slides/Day10_动态规划与实习综合冲刺.pptx` (7 页) | 1 SQL + 2 Python |

---

## 目录结构

```text
localcode-sql-python/
├── server.py               # 零依赖后端服务（SQL/Python 双判题引擎 + 课件接口）
├── index.html              # 极简纸墨风单页前端（10天总览 / PPT阅读器 / 双栏刷题舱）
├── problems.json           # 10 天课程元数据与 38 道结构化题库
├── launcher.pyw            # Windows 无黑框静默启动器（自动端口管理）
├── 双击启动_刷题软件.bat     # Windows 一键启动脚本
├── docs/                   # 3 篇系统文字教程（SQL基础 / SQL面试进阶 / Python算法）
├── slides/                 # 10 天完整可编辑 .pptx 课件及生成脚本
├── slides_cache/           # 预渲染的 75 页高清幻灯片（跨平台免 PowerPoint 直接浏览）
└── assets/                 # README 预览截图
```

---

## 开源协议

本项目基于 [MIT License](LICENSE) 开源，欢迎 Star、Fork 或自由添加你自己的题目到 `problems.json`。
