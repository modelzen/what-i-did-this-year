# 数据源接入、依赖安装与安全风险透明手册（Data Sources Guide v3.1）

> **公开发布核心底线**：
> 1. **零默认采集 + 空选中止**：没有任何默认数据源，只体检/读取用户显式勾选的来源；空选立即停止。
> 2. **装依赖前先讲清，绝不静默安装**：任何需要安装 CLI 工具、授权系统权限或使用第三方工具的来源，**动手前必须先向用户说明「装什么、怎么装、有没有风险、有没有零风险替代方案」**，经用户点头后再执行。
> 3. **微信默认走零风险截图喂料**：微信本地解密工具（如 `yichen-wechat-local-vault`）存在隐私/风控与操作复杂度风险，**绝不作为默认必装项**，优先让用户直接发朋友圈长截图或精选截图！
> 4. **浏览器控制彻底解耦（不绑死任何特定浏览器）**：不管是采集登录态网页还是最后验收，**用户当前 Agent 环境有什么浏览器控制能力就用什么**（例如内置 `browser` 工具、Playwright、Chrome DevTools MCP、Puppeteer、或用户已装的 `ego-browser` 等）；如果什么浏览器控制都没有，直接走**零工具手工方案**（用户截图、复制页面内容、或官方导出文件发给 Agent），**绝不强迫用户装特定浏览器**！
> 5. **永不触碰敏感支付账单**：默认排除支付宝与银行/支付明细。

---

## 总览：全数据源「依赖 · 风险 · 零风险替代方案」透明表

在 Stage 1 用户勾完数据源、跑完 `check_env.py` 后，**仅针对用户已勾选中尚未就绪的项**，把对应行的「要装什么 / 有无风险 / 零风险替代法」简明告诉用户：

| 数据源 | 所需依赖 / 权限 | 风险评级与说明 | 零风险 / 零安装替代方案 |
| :--- | :--- | :--- | :--- |
| **`photos`**（Apple 照片） | macOS 原生，无需装新软件；首次需点「允许控制照片」弹窗（或可选完全磁盘访问） | 🟢 **低风险**：纯本机只读，先扫元数据，选定 15–28 张高光图后才按 ID 导出 | 直接拖 15–25 张精选照片到对话或放进 `runs/<YEAR>/raw/manual_media/` |
| **`ai_agents`**（AI 本地日志） | 无外部依赖（纯本机只读扫描 Claude Code / Codex / Antigravity / Cursor 等目录） | 🟢 **低风险**：纯本地文件只读，脚本自动过滤 `sk-` / `token` / 密码 | 直接口述或贴出你和各 AI 工具的年度统计截图 |
| **`notes`**（Apple 备忘录） | macOS 原生，无需装软件；首次需点「允许控制备忘录」弹窗 | 🟢 **低风险**：纯本机只读，自动跳过上锁笔记与疑似密码/证件夹 | 手动复制几篇想展示的年度备忘录发给 Agent |
| **`browser`**（浏览器历史） | 无外部依赖（先复制 SQLite 副本再只读，不锁浏览器；Safari 需完全磁盘访问否则自动跳过） | 🟢 **低风险**：纯本机只读统计域占比与高峰时段，不上传外部 | 跳过此源即可 |
| **`github`** | 官方 GitHub CLI（`gh`，Mac 可 `brew install gh`，Win 可 `winget install GitHub.cli`）+ `gh auth login` | 🟡 **低风险（需官方登录）**：GitHub 官方开源工具，仅调用只读 GraphQL 查询年度贡献 | 打开你的 GitHub 主页截图贡献热力图 + 列出最满意的 2–3 个项目发给 Agent |
| **`feishu`**（飞书） | 官方飞书 CLI [`@larksuite/cli`](https://github.com/larksuite/cli)：`npm install -g @larksuite/cli@latest` → `lark-cli config init` → `lark-cli auth login --recommend`（可选装配套 Skills：`npx skills@latest add larksuite/cli`） | 🟡 **低风险（需官方 OAuth）**：只读拉取日历/文档/任务/脱敏摘要；注意工作内容与同事姓名脱敏 | 不选此源，或手动发今年关键项目/日程清单、飞书截图或复盘要点给 Agent |
| **`wechat`**（微信 / 朋友圈） | **默认无需装任何工具！**<br>（进阶自愿可选：[`mcncarl/yichen-skills`](https://github.com/mcncarl/yichen-skills) 中的 `yichen-wechat-local-vault`，安装命令：`npx skills@latest add mcncarl/yichen-skills --skill yichen-wechat-local-vault`） | 🟠 **较高风险提示（进阶本地解库）**：第三方微信本地数据库解密工具涉及读取本机加密库与复杂系统权限，存在隐私/账号风控与版本兼容风险，**严禁未经用户明确确认静默安装！** | ⭐ **强烈推荐默认方案**：直接把今年想展示的**朋友圈长截图 / 单条截图 / 复制文案**发给 Agent（0 安装、0 风险、隐私完全自己把控）；不想纳入也可直接不选 |
| **`apple_health`**（iPhone 健康） | 无需装任何软件（iPhone 原生导出 `export.zip` AirDrop 传电脑，纯 Python 流式只读） | 🟢 **低风险**：苹果系统官方导出包，全程离线本机解析 | 直接发 iPhone 健康 App 的年度步数/运动/睡眠总结截图 |
| **`weibo` / `bilibili` / `douban` / `weread` / `netease`** | 使用当前环境**任意可用的已登录浏览器控制工具**只读抓取（不索要账号密码、不强制装特定浏览器） | 🟡 **中低风险（登录态只读）**：仅在用户自己已登录的浏览器里只读浏览本年记录，不做点赞/发帖等写操作；严禁索要明文密码 | ⭐ **零依赖万能替代**：直接把各 App 的「年度报告截图 / 歌单红心截图 / 收藏夹或主页长截图」发给 Agent，Agent 识图一样能做出高质量分幕！ |
| **`youtube`** | 无需装软件：推荐 **Google Takeout** 官方导出 `watch-history.json`（或任意已登录浏览器只读） | 🟢 **低风险**：Google 官方数据导出 | 发 YouTube 观看记录/订阅频道截图 |
| **可选媒体工具 `ffmpeg`** | `brew install ffmpeg`（仅生成额外竖屏快剪 MP4 需要；生成互动 HTML 网页本身**完全不需要**） | 🟢 **低风险**：知名开源多媒体工具 | 不装完全不影响生成互动 HTML 和 PNG/GIF 导出台，自动跳过 MP4 合成 |

---

## 各数据源采集细则

### 1. Apple 照片与视频（`photos`）
- **采集脚本**：`collect_local.py --sources photos`
- **权限说明**：
  1. 默认通过 `osascript` 触发 macOS「允许控制照片」弹窗，只拉取元数据（id、日期、收藏、GPS、相册），不导出全库原片；待 Stage 4 选定 15–28 张高光图后再按 ID 精准导出；
  2. 若已授予「完全磁盘访问权限」，脚本自动切为高速只读 `Photos.sqlite`。
- **零权限/非 Mac 替代**：用户可直接挑选 15–28 张照片放进 `runs/<YEAR>/raw/manual_media/`。

### 2. AI Agent 本地会话记录（`ai_agents`）
- **采集脚本**：`collect_local.py --sources ai_agents`
- 自动只读扫描本机存在的 Claude Code / Codex / Antigravity / Cursor / WorkBuddy 目录（支持 `--extra-agent-dir` 追加），仅统计 prompt 时间戳、深夜时段与主题词，自动过滤密钥与大段代码。

### 3. Apple Notes 备忘录（`notes`）
- **采集脚本**：`collect_local.py --sources notes`
- 首次需用户点允许「控制备忘录」弹窗；自动跳过上锁笔记及含密码/证件/密钥字样的文件夹。

### 4. 浏览器历史记录（`browser`）
- **采集脚本**：`collect_local.py --sources browser`
- 自动把 Chrome / Arc / Edge / Brave（及已授权的 Safari）历史库复制到临时文件再只读，不锁浏览器；不勾选 `browser` 时严禁私自读取。

### 5. GitHub（`github`）
- **采集脚本**：`collect_local.py --sources github`
- 需官方 `gh` CLI 并登录（安装前先告知用户）；通过单次只读 GraphQL 拉取目标年份每日贡献日历、commit/PR/Review 与活跃仓库。若用户不想装 `gh`，发主页热力图截图 + 代表仓库说明即可。

### 6. 飞书（`feishu`）
- **依赖与安装**（仅在用户勾选飞书且同意安装时引导，绝不静默安装）：
  ```bash
  # 官方仓库：https://github.com/larksuite/cli
  npm install -g @larksuite/cli@latest
  lark-cli config init
  lark-cli auth login --recommend
  # 可选：安装官方飞书 Agent Skills（含日历/文档/IM/妙搭发布能力）
  npx skills@latest add larksuite/cli
  ```
- 若用户本机已装并已登录直接复用；若不想装 CLI，可让用户直接发今年关键项目清单、飞书截图或年终复盘要点。
- 只读采集日历/会议密度、文档里程碑、任务/OKR 与脱敏协作摘要，写入 `runs/<YEAR>/raw/feishu.jsonl`；严格脱敏同事真名与商业机密。

### 7. 微信聊天与朋友圈（`wechat`）—— **重点安全说明**
- **⭐ 方案 A（强烈推荐默认 · 零风险零折腾）**：
  - 主动建议用户：**「微信本地数据库读取工具操作较复杂且存在一定隐私/风控风险，最稳妥的方式是你直接打开微信朋友圈，把今年想放进总结的几条动态截成长图（或单条截图、复制文案）发给我，想晒哪条收哪条，零风险！」**
  - Agent 通过多模态识图提取日期、正文、配图与互动摘要，归一化写入 `runs/<YEAR>/raw/wechat.jsonl`；如果用户提供了单张原图，直接用于朋友圈实拍展示。
- **🟠 方案 B（仅进阶用户知悉风险并明确主动要求时使用）**：
  - 若用户本机已自行安装 [`yichen-wechat-local-vault`](https://github.com/mcncarl/yichen-skills)（安装命令：`npx skills@latest add mcncarl/yichen-skills --skill yichen-wechat-local-vault`），或明确表示愿意自行承担风险并主动要求安装：
    1. **必须先当面提醒风险**（涉及本机微信加密数据库读取、密钥提取与复杂权限配置，存在隐私/账号风控与微信版本兼容风险）；
    2. 取得用户明确同意后再按其说明初始化并**仅作只读查询**，抽取本人目标年份朋友圈与高层活跃统计，绝不复制明文库/密钥/wxid 进项目目录，绝不静默代装！

### 8. iPhone 健康（`apple_health`）
- **采集脚本**：`collect_local.py --sources apple_health --health-zip <path>`
- 固定 4 步引导：① 打开 iPhone「健康」App → ② 点右上角头像 → ③ 滑到底部「导出所有健康数据」→ ④ AirDrop 发送到电脑（脚本流式解析大 zip，恒定低内存，只读本年步数/运动/睡眠）。

### 9. 社交与文娱（`weibo`、`douban`、`bilibili`、`youtube`、`weread`、`netease`）
- **浏览器控制自适应原则（绝不绑死特定浏览器）**：
  1. 优先使用**当前对话环境里已经可用的任意浏览器控制工具**（例如内置 `browser` 工具、Playwright、Chrome DevTools MCP、Puppeteer、或用户已装的 `ego-browser`），在用户**自己已登录**的网页中**纯只读**提取本年记录，绝不索要账号密码、绝不做写操作；
  2. 如果当前环境没有任何浏览器控制工具（或用户不想折腾登录态），**立刻优雅切换为零依赖手工方案**：让用户直接把对应平台主页、歌单、收藏夹或平台年度报告**截长图 / 复制文本**发给 Agent，照样能做出完整且高还原的分幕！
- 各平台重点提取维度（均写入 `runs/<YEAR>/raw/<source>.jsonl` 与可选 `<source>.summary.json`）：
  - **微博（`weibo`）**：本年原创动态、时间、IP 属地、话题标签与配图；
  - **豆瓣（`douban`）**：本年看过/读过/听过的片名书名、日期、星级与短评（支持公开 ID / 浏览器 / 豆伴导出）；
  - **B站（`bilibili`）**：本年观看历史（带精确时间戳用于深夜侦探！）、收藏夹、高频 UP 主与分区分布；
  - **YouTube（`youtube`）**：优先 Google Takeout 导出的 `watch-history.json`（`--youtube-json`），或已登录浏览器/截图；
  - **微信读书（`weread`）**：本年已读书单、阅读时长与精选划线笔记；
  - **网易云音乐（`netease`）**：累计听歌数、最新红心歌单（前 15 首最易制造反差！）、本周单曲循环与历史总榜。
