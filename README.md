# LocalCode · 10 天 SQL & Python 算法沉浸式学习舱

> 一款**开箱即用、极简纸墨风**的本地 LeetCode 式桌面学习与刷题软件，内置完整的 **10 天渐进式课程 PPT（75 页）**、**38 道自动判题练习（20 SQL + 18 Python）**、**3 篇系统教材**、**单窗口 ChatGPT 内置分屏**、**专注计时与面试评分**、**GPT 专属 MD 巩固出题工坊** 以及 **Every Step Counts 能力成长日志**，专为数据分析（DA）/ 数据工程（DE）实习准备打造。

![LocalCode 界面预览](assets/preview.png)

---

## 一键下载安装（Windows & macOS，推荐）

**无需提前安装 Python，无需安装 .NET / Homebrew / Xcode**，发给任何人即可安装使用：

前往 [**GitHub Releases 最新版本页面**](https://github.com/kkc236/localcode-sql-python/releases/latest) 下载对应系统的安装包：

### Windows 10 / 11（x64）
- **`LocalCode-Setup-v3.3.0-win-x64.exe`**（约 61 MB，标准图形化安装向导，免管理员权限，自动创建桌面快捷方式、开始菜单与系统卸载入口；升级自动保留进度）
- **`LocalCode-Portable-v3.3.0-win-x64.zip`**（约 61 MB，免安装绿色版，解压后双击 `LocalCode.exe` 运行）

### macOS 13+（Apple Silicon M1/M2/M3/M4 & Intel）
- **`LocalCode-v3.3.0-mac-arm64.dmg`**（Apple Silicon M 系列芯片，原生 Swift + AppKit 双 `WKWebView` 内核 + 内置便携 Python 3.12）
- **`LocalCode-v3.3.0-mac-x64.dmg`**（Intel 芯片 Mac）
- **安装方式**：打开 `.dmg` 后把 **`LocalCode.app`** 拖入右侧 **`Applications`** 文件夹即可。
- **首次打开说明**（开源未公证应用）：若 macOS 提示“无法验证开发者”或“已损坏”，请右键 `LocalCode.app` → 点「打开」；若仍被 Gatekeeper 拦截，在「终端」执行一次：
  ```bash
  xattr -cr /Applications/LocalCode.app
  ```
  之后即可正常双击启动！你的刷题进度与自定义巩固题安全存储在 `~/Library/Application Support/LocalCode/`，升级替换 `.app` 不会丢失任何记录。

---

## 核心特性

- **真·单窗口双内核桌面端（Windows + macOS 完整复刻，自带 ChatGPT 分屏）**：
  - Windows 版基于 `.NET 9` + 双 Edge WebView2，macOS 版基于原生 Swift AppKit + 双 `WKWebView`；左侧学习舱直连 `127.0.0.1` 自动绕过本地代理，右侧内置真实浏览器并持久化保存 ChatGPT / DeepSeek / Gemini / Kimi / Claude 登录态、OAuth 弹窗登录、上次对话 URL 与分屏宽度；
  - 支持「复制提问上下文」「复制报错问 AI」一键带题提问。
- **沉浸式纸墨风编辑器 & 智能 SQL 积木辅助**：
  - 提供 **纸白 / 暖纸护眼 / 静谧暗夜** 三套低疲劳主题；
  - 实时语法高亮、自动软换行 + 像素对齐行号、窄分屏自适应、标准 SQL 逻辑自动换行格式化；
  - 新手友好的 **SQL 积木辅助**（CSPRNG 真随机洗牌 + 括号表达式整体成块 + 搭积木实时生成规范多行 SQL）。
- **PPT 进度记忆 + 双层图片缓存 + 草稿防丢**：
  - 自动记住你上次停留的页面、每天 PPT 读到第几页、代码草稿与半成品积木状态，重开软件无缝续接；
  - 全部 75 页 PPT 支持 ETag 304 缓存与后台预加载，翻页零闪烁，也支持一键调用本机 PowerPoint 打开原 `.pptx`。
- **专注计时、番茄钟与面试掌握度评分（S / A / B / C）**：
  - 单题自动有效计时（切屏或闲置 90 秒自动暂停）、`15m / 25m / 45m` 番茄专注倒计时、沉浸免打扰模式与「盲刷重测」；
  - 通关后按 **正确性（40）+ 一次精准度（20）+ 耗时效率（20）+ 独立完成度（20）** 生成透明评分卡。
- **巩固出题工坊（每题/每课专属 MD → GPT 出题 → 沙箱校验一键导入）**：
  - 全部题目与 10 天课程均配专属 Markdown 阐述文件（`problem_specs/`）与严格出题协议（[docs/GPT_PROBLEM_GENERATION_SPEC.md](docs/GPT_PROBLEM_GENERATION_SPEC.md)）；
  - 顶栏点 **`巩固出题`** 一键复制含你当前成绩/代码画像的 MD 发给右侧 GPT，再把 GPT 整段回复粘贴回来——后端先在本地 SQLite 3.49 / Python 3.12 沙箱跑通参考答案再纯追加导入（永不覆盖内置原题）。
- **Every Step Counts · 能力成长日志**：
  - 自动统计你通过真实代码点亮的 **16 项 DA/DE 实战技能**（含 GPT 巩固加练证明），支持一键生成可写进实习简历的专业技能表述。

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

## 开发者从源码运行 / 自行打包安装包

### 方式 A：跨平台源码直接启动（macOS / Linux / Windows，Python 3.10+ 零第三方依赖）
```bash
git clone https://github.com/kkc236/localcode-sql-python.git
cd localcode-sql-python
python server.py
```

### 方式 B：自行打包 Windows / macOS 免依赖安装程序
- **Windows**（需 Windows + .NET 9 SDK）：
  ```powershell
  powershell -ExecutionPolicy Bypass -File .\installer\build_installer.ps1 -Version 3.3.0
  ```
- **macOS**（需 macOS 13+ + Xcode Command Line Tools）：
  ```bash
  chmod +x installer/build_mac_dmg.sh
  ./installer/build_mac_dmg.sh 3.3.0 arm64   # Apple Silicon (M1-M4)
  ./installer/build_mac_dmg.sh 3.3.0 x64     # Intel Mac
  ```
打包产物会输出至 `release/` 目录。

---

## 目录结构

```text
localcode-sql-python/
├── server.py                  # 零依赖后端服务（SQLite/Python 判题、专注评分、MD 规范、沙箱验题导入、DATA_DIR 隔离）
├── index.html                 # 极简纸墨风单页前端（总览 / Every Step Counts / PPT / 练习舱 / 巩固工坊）
├── problems.json              # 10 天课程元数据与 38 道内置自动判题题库
├── problem_specs/             # 48 份单题与整课专属阐述 Markdown（供 GPT 精准出巩固题）
├── desktop/
│   ├── LocalCodeDesktop/      # Windows 原生 .NET 9 + 双 Edge WebView2 单窗口桌面端源码
│   └── LocalCodeMac/          # macOS 原生 Swift + AppKit + 双 WKWebView 单窗口桌面端源码
├── installer/                 # Windows Setup.exe 与 macOS .dmg 打包源码与脚本
├── .github/workflows/         # GitHub Actions macOS 云端自动编译、实机自检与发布流水线
├── docs/                      # 3 篇系统教材 + GPT 巩固出题总规范手册
├── slides/                    # 10 天可编辑 .pptx 课件及生成脚本
├── slides_cache/              # 预渲染的 75 页高清幻灯片
└── assets/                    # README 预览截图
```

---

## 开源协议

本项目基于 [MIT License](LICENSE) 开源，欢迎 Star、Fork，或直接把 Releases 中的安装程序分享给正在准备 DA / DE 实习的同学！
